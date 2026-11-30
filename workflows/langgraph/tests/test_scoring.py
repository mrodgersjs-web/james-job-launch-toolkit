import json
from datetime import date
from pathlib import Path

from james_launch import scoring
from james_launch.llm import LLM

FIX = Path(__file__).parent / "fixtures" / "role-sample.jsonl"
D = date(2026, 11, 30)


def rows():
    return [json.loads(l) for l in FIX.read_text().splitlines() if l.strip()]


def test_40_entries():
    for r in scoring.score_roles(rows(), D):
        assert len(r["scores"]) == 40 and r["tier"] in "ABC"
        for v in r["scores"].values():
            assert 0 <= v["score"] <= 10 and isinstance(v["evidence"], str) and isinstance(v["na"], bool)


def test_industry_na():
    s = {r["id"]: r for r in scoring.score_roles(rows(), D)}
    assert s["venue-r2"]["scores"]["B2"]["na"] and s["acme-r1"]["scores"]["B3"]["na"]
    assert not s["acme-r1"]["scores"]["B2"]["na"]


def test_cap_at_8():
    class NoEv(LLM):
        def judge(self, prompt, kind="score"):
            return {"ok": True, "score": 10, "evidence": "looks great", "na": False}
    assert scoring.score_roles(rows()[:1], D, llm=NoEv())[0]["scores"]["A1"]["score"] == 8


def test_undersourced():
    class Down(LLM):
        def judge(self, prompt, kind="score"):
            return {"ok": False, "blocked": "BLOCKED:LLM"}
    r = scoring.score_roles(rows()[:1], D, llm=Down())[0]
    assert r["scored_count"] < 30 and r["tier"] == "C" and r["gap_to_9"]["reason"] == "undersourced"


def test_cache_reused():
    calls = []

    class Count(LLM):
        def judge(self, prompt, kind="score"):
            calls.append(1)
            return super().judge(prompt, kind)
    cache, llm = {}, Count()
    scoring.score_roles(rows(), D, llm=llm, cache=cache)
    n = len(calls)
    scoring.score_roles(rows(), D, llm=llm, cache=cache)
    assert len(calls) == n


def test_byte_identical(tmp_path):
    outs = []
    for k in ("a", "b"):
        s = scoring.score_roles(rows(), D)
        sl, se = scoring.write_outputs(s, scoring.select(s, "r1"), tmp_path / k)
        assert b"generated_at" not in sl.read_bytes() + se.read_bytes()
        outs.append((sl.read_bytes(), se.read_bytes()))
    assert outs[0] == outs[1]


def test_no_c_fill():
    s = [{"id": "x", "tier": "C", "composite_fit": 5, "composite_actionability": 5, "posted_date": "2026-11-01"}]
    sel = scoring.select(s, "r")
    assert sel["selected"] == [] and sel["shortfall"] == 10

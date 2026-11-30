import json
from pathlib import Path

from james_launch import validate

FIX = Path(__file__).parent / "fixtures" / "role-sample.jsonl"


def test_research_rejects_malformed_date(tmp_path):
    row = json.loads(FIX.read_text().splitlines()[0])
    (tmp_path / "slice-1.jsonl").write_text(json.dumps(dict(row, posted_date="11/30/2026")) + "\n")
    r = validate.research(tmp_path)
    assert not r["ok"] and "bad_posted_date" in r["bad"][0]["errors"]


def test_research_accepts_z_forms(tmp_path):
    (tmp_path / "slice-1.jsonl").write_text(FIX.read_text())
    assert validate.research(tmp_path)["ok"]


def test_committed_research_valid():
    assert validate.research(Path(__file__).resolve().parents[3] / "packs/jobs/research")["ok"]


def _pack(tmp_path, verdict):
    f = tmp_path / "r1" / "01-x"
    f.mkdir(parents=True)
    (tmp_path / "r1" / "PACK.md").write_text("# pack")
    (f / "verdict.json").write_text(json.dumps(verdict))



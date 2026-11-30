"""Deterministic 40-criterion scoring, composites, tiers and selection."""
from __future__ import annotations

import hashlib
import json
import re
from datetime import date
from pathlib import Path
from typing import Any

from . import packs_in
from .llm import LLM

FIT = ["A", "B", "C", "D", "E", "H1", "H3", "H5"]
ACT = ["F", "G", "H2"]
RENTAL = re.compile(r"rental|mobility|fleet|car share|rent-a-car", re.I)
HOSP = re.compile(r"hospitality|venue|concession|food service|dining|catering|hotel|resort|stadium", re.I)
EVIDENCE = re.compile(r"F-[A-Z]+-\d+|posting:|research:", re.I)


def load_rubric() -> dict:
    return json.loads((packs_in() / "rubric/criteria-40.json").read_text(encoding="utf-8"))


def record_hash(row: dict) -> str:
    return hashlib.sha256(json.dumps(row, sort_keys=True).encode()).hexdigest()


def in_group(cid: str, groups: list[str]) -> bool:
    return cid[0] in groups or cid in groups


def _blob(row: dict) -> str:
    return " ".join(str(row.get(k, "")) for k in ("company", "title", "summary", "responsibilities", "must_haves", "ats"))


def _rule(cid: str, row: dict, run_date: date, corpus: list[dict], people: list[dict]) -> tuple[int, str, bool] | None:
    text = _blob(row).lower()
    if cid == "G1":
        try:
            age = (run_date - date.fromisoformat(str(row["posted_date"])[:10])).days
        except Exception:
            return 0, "", True
        s = 10 if age <= 7 else 9 if age <= 14 else 7 if age <= 21 else 5 if age <= 30 else 2
        return s, f"posting: posted_date {row['posted_date']} ({age} days)", False
    if cid == "C1":
        yrs = [int(x) for x in re.findall(r"(\d+)\+?\s*years", text)]
        if not yrs:
            return 0, "", True
        return (10 if max(yrs) <= 15 else 5), f"posting: {max(yrs)} years asked", False
    if cid == "C2":
        if re.search(r"master|mba|graduate degree", text):
            return 5, "posting: graduate degree named", False
        return 10, "posting: bachelor's or none; F-EDU-01", False
    if cid == "F2":
        if row.get("remote_ok"):
            return 10, "posting: remote_ok true", False
        return (7 if "hybrid" in text else 5), "posting: on-site or hybrid", False
    if cid == "G3":
        n = sum(1 for r in corpus if r.get("lane") == row.get("lane"))
        return (10 if n >= 5 else 4 + n), f"research: {n} similar rows in corpus", False
    if cid == "H2":
        co = str(row.get("company", "")).lower().split()[0] if row.get("company") else ""
        hits = [p for p in people if co and co in str(p.get("company", "")).lower()
                and p.get("relationship") in ("hiring-leader", "peer") and p.get("confidence") == "high"]
        return (9 if hits else 3), (f"research: {hits[0]['name']}" if hits else "no person found"), False
    if cid in ("H1", "H5"):
        mh = row.get("must_haves") or []
        if not mh:
            return 0, "", True
        unmet = [m for m in mh if re.search(r"certif|licen[cs]e|cdl|degree in|master", str(m), re.I)]
        if cid == "H1":
            pct = 100 * (len(mh) - len(unmet)) / len(mh)
            return (10 if pct >= 90 else max(1, int(pct / 10))), f"posting: {len(mh) - len(unmet)}/{len(mh)} must-haves matched", False
        s = {0: 10, 1: 7, 2: 4}.get(len(unmet), 1)
        return s, f"posting: {len(unmet)} unmet hard must-haves", False
    return None


def _na_industry(cid: str, row: dict) -> bool:
    text = _blob(row)
    if cid == "B2":
        return not RENTAL.search(text)
    if cid == "B3":
        return not HOSP.search(text)
    return False


def score_row(row: dict, rubric: dict, llm: LLM, run_date: date, corpus: list[dict], people: list[dict]) -> dict:
    scores: dict[str, dict] = {}
    for c in rubric["criteria"]:
        cid = c["id"]
        if _na_industry(cid, row):
            scores[cid] = {"score": 0, "evidence": "N/A: posting outside this industry", "na": True}; continue
        r = _rule(cid, row, run_date, corpus, people) if c.get("method") == "rule" or cid in ("G1", "C1", "C2", "H1", "H5") else None
        if r is not None:
            s, ev, na = r
        else:
            q = c["question"]
            if cid == "H3":
                q += " Judge James's most recent OPERATIONS role (Managing Director Denver, Sep 2023 to Sep 2026), not the Founder role."
            j = llm.judge(json.dumps({"criterion": cid, "question": q, "role": row}, sort_keys=True), "score")
            if not j.get("ok"):
                s, ev, na = 0, j.get("blocked", "BLOCKED:LLM"), True
            else:
                s, ev, na = int(j.get("score", 0)), str(j.get("evidence", "")), bool(j.get("na", False))
        s = max(0, min(10, int(s)))
        if s >= 9 and not EVIDENCE.search(ev):
            s = 8
        scores[cid] = {"score": s, "evidence": ev, "na": na}
    return scores


def composite(scores: dict, rubric: dict, groups: list[str]) -> float:
    w = {c["id"]: float(c["weight"]) for c in rubric["criteria"]}
    num = den = 0.0
    for cid, v in scores.items():
        if in_group(cid, groups) and not v["na"]:
            num += v["score"] * w[cid]; den += w[cid]
    return round(num / den, 3) if den else 0.0


def tier_of(scores: dict, fit: float, scored_count: int) -> str:
    if scored_count < 30:
        return "C"
    fits = [v["score"] for k, v in scores.items() if in_group(k, FIT) and not v["na"]]
    hi = sum(1 for v in scores.values() if not v["na"] and v["score"] >= 9)
    if fit >= 9.0 and min(fits, default=0) >= 7 and hi >= 12:
        return "A"
    if fit >= 8.0 and min(fits, default=0) >= 6:
        return "B"
    return "C"


def score_roles(rows: list[dict], run_date: date, people: list[dict] | None = None, llm: LLM | None = None,
                cache: dict | None = None) -> list[dict]:
    rubric = load_rubric()
    llm = llm or LLM()
    people = people or []
    cache = cache if cache is not None else {}
    out = []
    for row in rows:
        h = record_hash(row)
        if h in cache:
            scores = cache[h]
        else:
            scores = score_row(row, rubric, llm, run_date, rows, people)
            cache[h] = scores
        cnt = sum(1 for v in scores.values() if not v["na"])
        fit = composite(scores, rubric, FIT)
        act = composite(scores, rubric, ACT)
        t = tier_of(scores, fit, cnt)
        to9 = {c["id"]: c.get("to_reach_9", "") for c in rubric["criteria"] if not scores[c["id"]]["na"] and scores[c["id"]]["score"] < 9}
        if cnt < 30:
            to9 = {"reason": "undersourced"}
        out.append({**row, "scores": scores, "composite_fit": fit, "composite_actionability": act, "tier": t,
                    "gap_to_9": to9, "knockout": row.get("knockout"), "scored_count": cnt,
                    "preference_question": None, "record_hash": h})
    return out


def select(scored: list[dict], run_id: str, limit: int = 10, fill_with_c: bool = False) -> dict:
    live = [r for r in scored if not r.get("knockout")]
    live.sort(key=lambda r: (-r["composite_fit"], -r["composite_actionability"], str(r.get("posted_date", "")), r["id"]), reverse=False)
    live.sort(key=lambda r: str(r.get("posted_date", "")), reverse=True)
    live.sort(key=lambda r: (-r["composite_fit"], -r["composite_actionability"]))
    ab = [r["id"] for r in live if r["tier"] in ("A", "B")][:limit]
    shortfall = max(0, limit - len(ab))
    sel = list(ab)
    flagged = []
    if fill_with_c and shortfall:
        flagged = [r["id"] for r in live if r["tier"] == "C"][:shortfall]
        sel += flagged
    return {"run_id": run_id, "selected": sel, "shortfall": shortfall, "tier_c_fill_flagged": flagged}


def write_outputs(scored: list[dict], selected: dict, jobs_dir: Path) -> tuple[Path, Path]:
    """Deterministic files: sorted keys, no timestamps."""
    jobs_dir.mkdir(parents=True, exist_ok=True)
    sl = jobs_dir / "shortlist.jsonl"
    sl.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in scored), encoding="utf-8")
    se = jobs_dir / "selected.json"
    se.write_text(json.dumps(selected, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    return sl, se

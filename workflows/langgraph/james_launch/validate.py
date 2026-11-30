"""Row validation (research, people), shortlist and pack validation."""
from __future__ import annotations

import json
from datetime import date, datetime
from pathlib import Path

ROLE_REQ = ("id", "company", "title", "url", "posted_date", "verified_at", "lane", "must_haves", "risks")
PERSON_REQ = ("company", "name", "title", "source_url", "relationship")
LANES = {"core", "hospitality", "adjacent"}
RELS = {"hiring-leader", "peer", "would-report-to-james", "recruiter"}
METRIC = "simulated_panel_composite"
VERDICT_STATUS = {"PASS", "FAIL", "HOLD", "DEFERRED", "DEFERRED_MIROFISH"}


def valid_date(s) -> bool:
    try:
        return isinstance(s, str) and len(s) == 10 and date.fromisoformat(s) is not None
    except ValueError:
        return False


def valid_dt(s) -> bool:
    if not isinstance(s, str) or "T" not in s:
        return False
    for fmt in ("%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%MZ", "%Y-%m-%dT%H:%M:%S.%fZ", "%Y-%m-%dT%H:%M:%S%z"):
        try:
            datetime.strptime(s, fmt); return True
        except ValueError:
            pass
    return False


def role_errors(r: dict) -> list[str]:
    e = [f"missing:{k}" for k in ROLE_REQ if k not in r]
    if "posted_date" in r and not valid_date(r["posted_date"]):
        e.append("bad_posted_date")
    if "verified_at" in r and not valid_dt(r["verified_at"]):
        e.append("bad_verified_at")
    if "url" in r and not str(r["url"]).startswith("http"):
        e.append("bad_url")
    if "lane" in r and r["lane"] not in LANES:
        e.append("bad_lane")
    return e


def person_errors(p: dict) -> list[str]:
    e = [f"missing:{k}" for k in PERSON_REQ if k not in p]
    if p.get("relationship") not in RELS:
        e.append("bad_relationship")
    return e


def research(d: Path) -> dict:
    bad, n, n_people = [], 0, 0
    for f in sorted(Path(d).glob("*.jsonl")):
        people = f.name.startswith("people")
        if not (people or f.name.startswith(("slice-", "daily-"))):
            continue  # slice-1-overrides.jsonl is a role row with a human recency_override flag; it counts
        for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            if people:
                n_people += 1
            else:
                n += 1
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                bad.append({"file": f.name, "line": i, "errors": ["json"]}); continue
            e = person_errors(r) if people else role_errors(r)
            if e:
                bad.append({"file": f.name, "line": i, "errors": e})
    return {"ok": not bad, "rows": n, "people": n_people, "bad": bad}


def shortlist(jobs: Path) -> dict:
    errs = []
    sl = jobs / "shortlist.jsonl"
    if not sl.is_file():
        return {"ok": False, "errors": ["missing_shortlist"]}
    for i, line in enumerate(sl.read_text().splitlines(), 1):
        r = json.loads(line)
        if len(r.get("scores", {})) != 40:
            errs.append(f"line {i}: scores != 40")
        if r.get("tier") not in ("A", "B", "C"):
            errs.append(f"line {i}: tier")
    if not (jobs / "selected.json").is_file():
        errs.append("missing_selected")
    return {"ok": not errs, "errors": errs}


def pack(deliverables: Path, run: str | None = None, ledger: Path | None = None) -> dict:
    errors: list[dict] = []
    if not run and ledger is not None:
        rows = [json.loads(l) for l in (ledger / "runs.jsonl").read_text().splitlines() if l.strip()] if (ledger / "runs.jsonl").is_file() else []
        starts = [r for r in rows if r.get("type") == "run_started"]
        run = starts[-1]["run_id"] if starts else None
    if not run:
        return {"ok": False, "errors": [{"id": "stale_pack", "detail": "no run id"}]}
    folder = deliverables / run
    if not (folder / "PACK.md").is_file():
        return {"ok": False, "run_id": run, "errors": [{"id": "stale_pack", "detail": f"{folder}/PACK.md missing"}]}
    for v in sorted(folder.glob("*/verdict.json")):
        d = json.loads(v.read_text())
        if d.get("metric_type") != METRIC or d.get("status") not in VERDICT_STATUS:
            errors.append({"id": "wrong_metric_type", "detail": str(v)})
        for rp in d.get("receipts", []):
            if not (v.parent / rp).exists():
                errors.append({"id": "missing_receipt", "detail": f"{v.parent.name}/{rp}"})
    return {"ok": not errors, "run_id": run, "errors": errors}

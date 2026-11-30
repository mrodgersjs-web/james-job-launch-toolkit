import json
import shutil
from pathlib import Path

from james_launch import nodes

FIX = Path(__file__).parent / "fixtures" / "role-sample.jsonl"


def _state(tmp_path, rows):
    r = tmp_path / "research"
    r.mkdir()
    (r / "slice-1.jsonl").write_text("".join(json.dumps(x) + "\n" for x in rows))
    return {"run_id": "t-0001", "date": "2026-11-30", "status_counts": {},
            "paths": {"research": str(r), "jobs": str(tmp_path / "jobs"), "deliverables": str(tmp_path / "d"), "ledger": str(tmp_path / "l")}}


def test_discover_drops_bad_row(tmp_path):
    good = json.loads(FIX.read_text().splitlines()[0])
    bad = dict(good, id="bad", posted_date="2026-13-45")
    out = nodes.discover(_state(tmp_path, [good, bad]))
    assert [c["id"] for c in out["candidates"]] == ["acme-r1"] and out["receipts"]
    rec = list((tmp_path / "root/packs/ledger/receipts/t-0001").glob("*lint.json"))
    assert json.loads(rec[0].read_text())["status"] == "FAIL"


def test_stale_knockout(tmp_path):
    good = json.loads(FIX.read_text().splitlines()[0])
    st = _state(tmp_path, [])
    st["candidates"] = [dict(good, posted_date="2026-10-01"), dict(good, id="ov", posted_date="2026-10-01", recency_override=True)]
    out = nodes.knockouts(st)["candidates"]
    assert out[0]["knockout"] and not out[1].get("knockout")


def test_contacts_hold_names_missing():
    c = nodes.contacts_for({"company": "Acme"}, [{"company": "Acme", "name": "A", "relationship": "peer"}])
    assert c["hold"].startswith("HOLD:CONTACTS") and "hiring-leader" in c["hold"]
    ok = nodes.contacts_for({"company": "Acme"}, [{"company": "Acme", "name": n, "relationship": r} for n, r in
                                                  [("A", "peer"), ("B", "peer"), ("C", "hiring-leader")]])
    assert ok["hold"] is None

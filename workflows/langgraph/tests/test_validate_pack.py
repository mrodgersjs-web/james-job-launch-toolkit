import json
from pathlib import Path

from james_launch import validate

FIX = Path(__file__).parent / "fixtures" / "role-sample.jsonl"


def _pack(root, verdict):
    run = root / "r1"
    role = run / "acme-r1"
    role.mkdir(parents=True)
    (run / "PACK.md").write_text("# pack\n")
    (role / "verdict.json").write_text(json.dumps({"role_id": "acme-r1", **verdict}))


def test_pack_errors(tmp_path):
    _pack(tmp_path, {"metric_type": "probability", "status": "PASS", "receipts": ["receipts/nope.json"]})
    ids = {e["id"] for e in validate.pack(tmp_path, "r1")["errors"]}
    assert ids == {"wrong_metric_type", "missing_receipt"}
    assert validate.pack(tmp_path, "r2")["errors"][0]["id"] == "stale_pack"


def test_pack_ok_from_ledger(tmp_path):
    _pack(tmp_path, {"metric_type": "simulated_panel_composite", "status": "DEFERRED_MIROFISH", "receipts": []})
    led = tmp_path / "ledger"
    led.mkdir()
    (led / "runs.jsonl").write_text(json.dumps({"type": "run_started", "run_id": "r1"}) + "\n")
    assert validate.pack(tmp_path, None, led)["ok"]

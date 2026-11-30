"""gate_run: pick a transport (local, ssh, none, offline), run the gate, write a receipt. Missing = DEFERRED, never PASS."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import REPO, packs_out

DESLOP = REPO / "skills/slopmonster/tools/deslop.py"
REMOTE = {"s1gate": "rig-s1gate", "jev_image": "jev-image", "jev_median3": "rig-s1gate"}


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def receipts_dir(run_id: str) -> Path:
    return packs_out() / "ledger" / "receipts" / run_id


def write_receipt(rec: dict, dest_dir: Path | None = None) -> Path:
    """Write a receipt under <out>/packs/ledger/receipts/<run>/ and optionally a copy in dest_dir."""
    run = rec["receipt_id"].split("|")[0] if "|" in rec["receipt_id"] else rec.get("run_id", "adhoc")
    d = receipts_dir(run)
    d.mkdir(parents=True, exist_ok=True)
    name = rec["receipt_id"].replace("|", "-") + ".json"
    p = d / name
    p.write_text(json.dumps(rec, indent=2, sort_keys=True), encoding="utf-8")
    if dest_dir is not None:
        dest_dir.mkdir(parents=True, exist_ok=True)
        (dest_dir / name).write_text(json.dumps(rec, indent=2, sort_keys=True), encoding="utf-8")
        return dest_dir / name
    return p


def _base(run_id: str, role: str, nn: int, gate: str, step: str, artifact_id: str, data: bytes) -> dict:
    h = sha(data)
    return {"receipt_id": f"{run_id}|{role}-{nn:02d}-{gate}", "run_id": run_id, "step": step, "gate": gate,
            "subject": f"{artifact_id}:{h[:12]}", "artifact": artifact_id, "artifact_sha256": h, "status": "DEFERRED",
            "label": "", "probabilities": {}, "confidence": None, "decision_id": "", "command": "",
            "exit_code": None, "transport": "none", "stdout_excerpt": "", "at": now()}


def _status_from_exit(code: int) -> str:
    return {0: "PASS", 1: "FAIL", 2: "HOLD"}.get(code, "DEFERRED")


def gate_run(gate: str, args: list[str], data: bytes, *, run_id: str, role: str, nn: int, step: str,
             artifact_id: str, dest_dir: Path | None = None) -> dict:
    rec = _base(run_id, role, nn, gate, step, artifact_id, data)
    full = ""
    if gate == "deslop":
        cmd = [sys.executable, str(DESLOP), "--text", data.decode("utf-8", "replace")]
        rec["command"] = "deslop.py --text <artifact>"
        if not DESLOP.is_file():
            rec["transport"] = "none"
        else:
            try:
                p = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
                rec.update(transport="local", exit_code=p.returncode, status="PASS" if p.returncode == 0 else "FAIL",
                           stdout_excerpt=(p.stdout or p.stderr)[-400:])
            except Exception as e:  # noqa: BLE001
                rec.update(transport="local", stdout_excerpt=str(e)[:200])
        write_receipt(rec, dest_dir)
        return rec
    binary = REMOTE.get(gate)
    if os.environ.get("JL_GATE_MODE") == "offline":
        rec.update(transport="offline", stdout_excerpt="JL_GATE_MODE=offline: not called")
        write_receipt(rec, dest_dir)
        return rec
    host = os.environ.get("JL_GATE_HOST", "")
    rec["command"] = " ".join([binary or gate] + args + ["--subject", rec["subject"]])
    try:
        if binary and shutil.which(binary):
            p = subprocess.run([binary, *args, "--subject", rec["subject"]], input=data, capture_output=True, timeout=180)
            rec["transport"] = "local"
        elif binary and host:
            remote = " ".join([binary, *args, "--subject", rec["subject"]])
            p = subprocess.run(["ssh", "-o", "BatchMode=yes", host, remote], input=data, capture_output=True, timeout=240)
            rec["transport"] = "ssh"
        else:
            rec["transport"] = "none"
            write_receipt(rec, dest_dir)
            return rec
        out = p.stdout.decode("utf-8", "replace")
        full = out
        rec.update(exit_code=p.returncode, status=_status_from_exit(p.returncode), stdout_excerpt=out[-400:])
        if rec["transport"] == "ssh" and p.returncode == 255:
            rec["status"] = "DEFERRED"
        try:
            j = json.loads(out)
            for k in ("label", "probabilities", "confidence", "decision_id"):
                if k in j:
                    rec[k] = j[k]
        except Exception:
            pass
    except Exception as e:  # noqa: BLE001
        rec.update(status="DEFERRED", stdout_excerpt=str(e)[:200])
    write_receipt(rec, dest_dir)
    if full:
        rec["_stdout"] = full  # full output for callers; not persisted in the receipt
    return rec


def simple_receipt(gate: str, status: str, *, run_id: str, role: str, nn: int, step: str, artifact_id: str,
                   data: bytes, detail: str = "", dest_dir: Path | None = None) -> dict:
    """Receipt for in-process gates (fact_audit, lint, mirofish)."""
    rec = _base(run_id, role, nn, gate, step, artifact_id, data)
    rec.update(status=status, transport="local" if gate in ("fact_audit", "lint") else rec["transport"],
               stdout_excerpt=detail[:400])
    write_receipt(rec, dest_dir)
    return rec

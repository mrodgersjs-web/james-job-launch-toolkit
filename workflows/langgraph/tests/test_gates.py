import json
import os
import subprocess

from james_launch import REPO, gates


def _bin(tmp_path, name, body):
    d = tmp_path / "fakebin"
    d.mkdir(exist_ok=True)
    p = d / name
    p.write_text("#!/bin/sh\ncat >/dev/null\n" + body)
    p.chmod(0o755)
    return d


def test_offline_with_fake_binary(tmp_path, monkeypatch):
    monkeypatch.setenv("PATH", str(_bin(tmp_path, "rig-s1gate", "exit 0\n")) + os.pathsep + os.environ["PATH"])
    for g in ("s1gate", "jev_image", "jev_median3"):
        r = gates.gate_run(g, ["check"], b"t", run_id="r1", role="x", nn=1, step="s", artifact_id="a")
        assert r["status"] == "DEFERRED" and r["transport"] == "offline"


def test_local_pass(tmp_path, monkeypatch):
    monkeypatch.delenv("JL_GATE_MODE")
    monkeypatch.setenv("PATH", str(_bin(tmp_path, "rig-s1gate", "echo '{\"label\":\"ok\"}'\nexit 0\n")) + os.pathsep + os.environ["PATH"])
    r = gates.gate_run("s1gate", ["check"], b"hello", run_id="r1", role="x", nn=1, step="s", artifact_id="note")
    assert r["transport"] == "local" and r["status"] == "PASS" and r["label"] == "ok"
    assert r["subject"] == "note:" + gates.sha(b"hello")[:12]


def test_ssh(tmp_path, monkeypatch):
    monkeypatch.delenv("JL_GATE_MODE")
    monkeypatch.setenv("PATH", str(_bin(tmp_path, "ssh", "exit 0\n")) + os.pathsep + "/usr/bin:/bin")
    monkeypatch.setenv("JL_GATE_HOST", "u@h")
    assert gates.gate_run("jev_image", ["check"], b"x", run_id="r1", role="x", nn=2, step="s", artifact_id="a")["transport"] == "ssh"


def test_none_deferred(monkeypatch):
    monkeypatch.delenv("JL_GATE_MODE")
    monkeypatch.setenv("PATH", "/usr/bin:/bin")
    r = gates.gate_run("s1gate", ["check"], b"x", run_id="r1", role="x", nn=3, step="s", artifact_id="a")
    assert r["status"] == "DEFERRED" and r["transport"] == "none"


def test_receipts_under_jl_root(tmp_path):
    before = subprocess.run(["git", "diff", "--name-only"], cwd=REPO, capture_output=True, text=True).stdout
    gates.gate_run("s1gate", ["check"], b"x", run_id="r9", role="x", nn=1, step="s", artifact_id="a")
    files = list((tmp_path / "root/packs/ledger/receipts/r9").glob("*.json"))
    assert files and json.loads(files[0].read_text())["status"] == "DEFERRED"
    after = subprocess.run(["git", "diff", "--name-only"], cwd=REPO, capture_output=True, text=True).stdout
    assert set(after.split()) <= set(before.split())


def test_deslop_local():
    r = gates.gate_run("deslop", [], b"We ran 37 airport operations.", run_id="r1", role="x", nn=4, step="s", artifact_id="a")
    assert r["transport"] == "local" and r["status"] in ("PASS", "FAIL")

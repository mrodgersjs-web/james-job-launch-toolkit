import json
import os
import subprocess
import sys
from pathlib import Path

from james_launch import REPO, cli

from data_gates import needs_research  # noqa: E402


def run(args, capsys):
    code = cli.main(args + ["--json"])
    return code, json.loads(capsys.readouterr().out)


def test_envelope_and_unknown_verb(capsys):
    code, env = run(["nosuch", "verb"], capsys)
    assert code == 3 and set(env) == {"ok", "noun", "verb", "exit", "data", "receipts", "holds", "generated_at"}
    assert run(["kpi", "bogus"], capsys)[0] == 3


def test_help_has_no_send_or_submit(capsys):
    cli.main(["--help"])
    out = capsys.readouterr().out.lower()
    for n, vs in cli.COMMANDS.items():
        assert "send" not in vs and "submit" not in vs
    assert "send" not in " ".join(sum(cli.COMMANDS.values(), []))


def test_ledger_and_kpi(capsys, tmp_path):
    code, env = run(["ledger", "append", "--name", "touches", "--data", '{"type":"note"}'], capsys)
    assert code == 0 and (tmp_path / "root/packs/ledger/touches.jsonl").is_file()
    assert run(["ledger", "append", "--name", "bad", "--data", "{}"], capsys)[0] == 3
    code, env = run(["kpi", "show", "--week", "current"], capsys)
    assert code == 0 and "next_change" in env["data"]


@needs_research
def test_run_start_jl_root_clean_tree(tmp_path):
    d = tmp_path / "fakebin"
    d.mkdir()
    (d / "rig-s1gate").write_text("#!/bin/sh\nexit 0\n")
    (d / "rig-s1gate").chmod(0o755)
    env = dict(os.environ, PATH=str(d) + os.pathsep + os.environ["PATH"], MIROFISH_URL="http://127.0.0.1:9")
    before = subprocess.run(["git", "diff", "--name-only"], cwd=REPO, capture_output=True, text=True).stdout
    p = subprocess.run([sys.executable, "-m", "james_launch.cli", "run", "start", "--stage", "all", "--date", "2026-11-30", "--json"],
                       env=env, capture_output=True, text=True, cwd=REPO, timeout=600)
    e = json.loads(p.stdout)
    assert p.returncode in (0, 2) and e["exit"] == p.returncode
    rid = e["data"]["run_id"]
    root = tmp_path / "root/packs"
    assert (root / "deliverables" / rid / "PACK.md").is_file()
    assert (root / "jobs/shortlist.jsonl").is_file() and (root / "jobs/selected.json").is_file()
    recs = [json.loads(x.read_text()) for x in (root / "ledger/receipts" / rid).glob("*s1gate.json")]
    assert recs and all(r["status"] == "DEFERRED" and r["transport"] == "offline" for r in recs)
    after = subprocess.run(["git", "diff", "--name-only"], cwd=REPO, capture_output=True, text=True).stdout
    assert not {f for f in set(after.split()) - set(before.split()) if not f.startswith("packs/deliverables/")}
    v = subprocess.run([sys.executable, "-m", "james_launch.cli", "validate", "pack", "--dir", str(root / "deliverables"), "--run", rid, "--json"],
                       env=env, capture_output=True, text=True, cwd=REPO)
    assert v.returncode == 0, v.stdout


def test_validate_pack_names_error(capsys, tmp_path):
    code, env = run(["validate", "pack", "--dir", str(tmp_path), "--run", "nope"], capsys)
    assert code == 1 and "stale_pack" in json.dumps(env)

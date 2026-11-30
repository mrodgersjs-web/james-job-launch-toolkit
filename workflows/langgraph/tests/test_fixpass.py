import json
import os
import sys
import types
from pathlib import Path

import pytest

from james_launch import cli, graph, ledger, lint, nodes, resume, scoring

from data_gates import needs_facts  # noqa: E402


def test_ledger_win32_fallback_lock(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setitem(sys.modules, "msvcrt", None)  # import fails -> spinlock
    with ledger.locked(tmp_path):
        assert (tmp_path / ".lock.excl").exists()
    assert not (tmp_path / ".lock.excl").exists()
    ledger.append("touches", {"type": "note"}, tmp_path)
    assert ledger.read("touches", tmp_path)[0]["type"] == "note"


def test_ledger_stale_lockfile(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setitem(sys.modules, "msvcrt", None)
    lf = tmp_path / ".lock.excl"
    lf.write_text("1")
    os.utime(lf, (0, 0))
    with ledger.locked(tmp_path):
        pass


def test_no_toplevel_fcntl():
    assert "import fcntl\n" not in Path(ledger.__file__).read_text().split("def ")[0]


def _role(i):
    return {"id": f"r{i}", "company": f"Co{i}", "title": "VP Operations", "location": "Denver", "posted_date": "2026-11-25",
            "must_haves": ["P&L"], "url": "https://x"}


def test_score_file_directory(tmp_path, monkeypatch, capsys):
    calls = {}
    monkeypatch.setattr(scoring, "score_roles", lambda rows, d: calls.setdefault("rows", rows) or rows)
    monkeypatch.setattr(scoring, "select", lambda s, rid: {"selected": []})
    monkeypatch.setattr(scoring, "write_outputs", lambda *a: None)
    for n in ("slice-1.jsonl", "slice-2.jsonl"):
        (tmp_path / n).write_text(json.dumps(_role(n[6])) + "\n")
    (tmp_path / "people.jsonl").write_text(json.dumps({"name": "x"}) + "\n")
    code = cli.main(["score", "file", "--in", str(tmp_path), "--json"])
    env = json.loads(capsys.readouterr().out)
    assert code == 0 and env["data"]["count"] == 2 and [r["id"] for r in calls["rows"]] == ["r1", "r2"]


@needs_facts
def test_lint_dollars():
    assert not [i for i in lint.check_text("Ran a $65-95M annual revenue operation.") if i["rule"] == "dollar"]
    assert [i for i in lint.check_text("The band is $155K-$165K.") if i["rule"] == "dollar"]
    assert [i for i in lint.check_text("A salary of $100,000 is fine.") if i["rule"] == "dollar"]
    assert [i for i in lint.check_text("My base was $65-95M.") if i["rule"] == "dollar"]


def test_stage_single_node(monkeypatch, tmp_path):
    hit = []
    for n in graph.ORDER:
        monkeypatch.setattr(nodes, n, (lambda name: lambda s: hit.append(name) or {})(n))
    graph.run("r", "2026-11-30", {"research": "", "jobs": "", "deliverables": str(tmp_path), "ledger": str(tmp_path)}, stage="kpi")
    assert hit == ["kpi"]
    with pytest.raises(ValueError):
        graph.build_graph("bogus")


def test_followup_fixture_ledger(tmp_path):
    led = tmp_path / "ledger"
    ledger.append("touches", {"role_id": "a", "company": "Acme", "value": {"touch_id": "t1", "person": "Pat Lee", "sent_at": "2026-11-16"}}, led)
    ledger.append("touches", {"role_id": "b", "company": "Beta", "value": {"touch_id": "t2", "person": "Sam Roe", "sent_at": "2026-11-16"}}, led)
    ledger.append("touches", {"role_id": "c", "company": "Cee", "value": {"touch_id": "t3", "person": "Kim Ng", "sent_at": "2026-11-27"}}, led)
    ledger.append("replies", {"role_id": "b", "value": {"touch_id": "t2"}}, led)
    st = {"run_id": "run1", "date": "2026-11-30", "paths": {"ledger": str(led), "deliverables": str(tmp_path / "d")}, "kpis": {}}
    out = nodes.followup(st)
    f = json.loads((tmp_path / "d/run1/followups/followups.json").read_text())
    assert [x["touch_id"] for x in f] == ["t1"] and out["kpis"]["followups_due"] == 1
    assert f[0]["sent"] is False and f[0]["status"] in ("DEFERRED", "HOLD", "PASS", "FAIL")
    assert (tmp_path / "d/run1/followups/messages.md").is_file()
    assert len(list((tmp_path / "d/run1/followups/receipts").glob("*.json"))) == 2
    assert nodes.business_days_between(__import__("datetime").date(2026, 11, 20), __import__("datetime").date(2026, 11, 30)) == 6


def test_jev_medians_stub(tmp_path, monkeypatch):
    b = tmp_path / "bin"; b.mkdir()
    log = tmp_path / "calls.log"
    (b / "rig-s1gate").write_text(f"""#!/bin/sh
echo "$@" >> {log}
if [ "$1" = "cache-clear" ]; then exit 0; fi
n=$(grep -c '^check' {log})
echo '{{"label":"pass","decision_id":"d'$n'","table":{{"grade":'$((6+n))'}}}}'
exit 0
""")
    (b / "rig-s1gate").chmod(0o755)
    monkeypatch.setenv("PATH", str(b) + os.pathsep + os.environ["PATH"])
    monkeypatch.setenv("JL_GATE_MODE", "local")
    m = nodes.jev_medians("clean text", "run1", "role", tmp_path / "rec")
    assert m == [8.0, 11.0]
    lines = log.read_text().splitlines()
    assert lines[0] == "cache-clear resume.screen" and lines[1].startswith("check resume.screen --file")
    assert sum(l.startswith("cache-clear") for l in lines) == 6
    monkeypatch.setenv("JL_GATE_MODE", "offline")
    assert nodes.jev_medians("x", "r", "role") == [None, None]


def test_tunnel_missing_ssh(monkeypatch, capsys):
    monkeypatch.setenv("JL_GATE_HOST", "example")
    monkeypatch.setattr(cli.shutil, "which", lambda n: None)
    code = cli.main(["tunnel", "start", "--json"])
    env = json.loads(capsys.readouterr().out)
    assert code == 4 and "ssh" in env["data"]["reason"]


def test_tunnel_stop_win32(monkeypatch, capsys):
    seen = []
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setattr(cli.subprocess, "run", lambda a, **k: seen.append(a))
    cli._kill(123)
    assert seen == [["taskkill", "/PID", "123", "/T", "/F"]]


def test_docx2pdf_render(tmp_path, monkeypatch):
    d = tmp_path / "CLEAN.docx"; d.write_bytes(b"x")
    fake = types.SimpleNamespace(convert=lambda a, b: Path(b).write_bytes(b"%PDF"))
    monkeypatch.setitem(sys.modules, "docx2pdf", fake)
    r = resume.render(d)
    assert r["status"] == "rendered" and r["pdf"].endswith("CLEAN.pdf")


def test_tier_c_key():
    s = scoring.select([], "r")
    assert "tier_c_fill_flagged" in s and "tier_c_fill" not in s

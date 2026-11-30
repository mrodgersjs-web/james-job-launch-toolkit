"""james-launch <noun> <verb> [flags] --json. Exit: 0 ok, 1 FAIL, 2 HOLD/DEFERRED, 3 usage, 4 blocked.
There is no send or submit verb: messages are drafts James sends himself."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import signal
import subprocess
import sys
from datetime import date as _date, datetime, timezone
from pathlib import Path

from . import REPO, load_dotenv, packs_in, packs_out

COMMANDS = {
    "run": ["start"], "score": ["file"], "resume": ["build", "render"], "contacts": ["build"], "outreach": ["draft"],
    "verify": ["panel"], "kpi": ["show"], "ledger": ["append", "list"], "validate": ["research", "shortlist", "pack"],
    "lint": ["check"], "doctor": ["check"], "tunnel": ["start", "stop"], "update": ["skills"],
}
HELP = "james-launch <noun> <verb> [flags] --json\n" + "\n".join(f"  {n} {'|'.join(v)}" for n, v in COMMANDS.items()) + \
    "\nExit codes: 0 ok, 1 FAIL, 2 HOLD or DEFERRED, 3 usage, 4 blocked. No send or submit verb exists."


class Usage(Exception):
    pass


def envelope(noun, verb, code, data=None, receipts=None, holds=None) -> dict:
    return {"ok": code == 0, "noun": noun, "verb": verb, "exit": code, "data": data or {}, "receipts": receipts or [],
            "holds": holds or [], "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}


def _parser(noun: str, verb: str) -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog=f"james-launch {noun} {verb}", add_help=False, exit_on_error=False)
    p.add_argument("--json", action="store_true")
    for f in ("--stage", "--date", "--roles", "--deliverables", "--in", "--role", "--mode", "--week", "--name", "--data",
              "--path", "--dir", "--run", "--ledger"):
        p.add_argument(f, dest=f.strip("-").replace("-", "_"))
    return p


def _scored_role(role_id: str) -> dict:
    sl = packs_out() / "jobs/shortlist.jsonl"
    rows = [json.loads(l) for l in sl.read_text().splitlines()] if sl.is_file() else []
    if not rows:
        from .nodes import _read_jsonl
        rows = _read_jsonl(sorted((packs_in() / "jobs/research").glob("slice-*.jsonl")))
    for r in rows:
        if r.get("id") == role_id:
            return r
    raise Usage(f"unknown role {role_id}")


def _kill(pid: int) -> None:
    if sys.platform == "win32":
        subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)
    else:
        os.kill(pid, signal.SIGTERM)


def run_cmd(noun: str, verb: str, a) -> tuple[int, dict, list, list]:
    from . import kpi, ledger, lint, resume, scoring, validate
    if noun == "run":
        from .graph import default_paths, run
        from .state import mint_run_id
        d = a.date or _date.today().isoformat()
        paths = default_paths()
        if a.deliverables:
            paths["deliverables"] = a.deliverables
        Path(paths["deliverables"]).mkdir(parents=True, exist_ok=True)
        rid = mint_run_id(Path(paths["deliverables"]), d)
        (Path(paths["deliverables"]) / rid).mkdir(parents=True)
        ledger.append("runs", {"run_id": rid, "type": "run_started", "value": {"stage": a.stage or "all"}}, Path(paths["ledger"]))
        st = run(rid, d, paths, stage=a.stage or "all")
        holds = st.get("holds", [])
        statuses = [p.get("status") for p in st.get("role_packs", {}).values()]
        code = 4 if st.get("status_counts", {}).get("blocked") else 1 if "FAIL" in statuses else 2 if (holds or any(s != "PASS" for s in statuses)) else 0
        data = {"run_id": rid, "pack": str(Path(paths["deliverables"]) / rid / "PACK.md"), "selected": st.get("selected", []),
                "status_counts": st.get("status_counts", {}), "kpis": st.get("kpis", {})}
        return code, data, st.get("receipts", []), holds
    if noun == "score":
        if not a.__dict__["in"]:
            raise Usage("--in required")
        src = Path(a.__dict__["in"])
        files = sorted(q for q in src.glob("*.jsonl") if q.name.startswith(("slice-", "daily-"))) if src.is_dir() else [src]
        rows = [json.loads(l) for f in files for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]
        scored = scoring.score_roles(rows, _date.fromisoformat(a.date) if a.date else _date.today())
        sel = scoring.select(scored, "adhoc")
        scoring.write_outputs(scored, sel, packs_out() / "jobs")
        return 0, {"rows": len(scored), "count": len(scored), "files": [f.name for f in files], "selected": sel}, [], []
    if noun == "resume":
        if not a.role:
            raise Usage("--role required")
        role = _scored_role(a.role)
        out = packs_out() / "deliverables" / "adhoc" / a.role
        if verb == "build":
            r = resume.build(resume.spec_for(role), out)
            return (0 if r["audit"]["ok"] else 2), {"audit": r["audit"], "clean": r["clean"], "render": r["render"]}, [], ([] if r["audit"]["ok"] else ["HOLD:FACT_AUDIT"])
        docx = out / "CLEAN.docx"
        if not docx.is_file():
            return 2, {"render": "not_rendered", "reason": "CLEAN.docx missing"}, [], ["HOLD:NO_CLEAN"]
        r = resume.render(docx)
        return (0 if r["status"] == "rendered" else 2), r, [], []
    if noun == "contacts":
        from .nodes import _read_jsonl, contacts_for
        c = contacts_for(_scored_role(a.role or ""), _read_jsonl(sorted((packs_in() / "jobs/research").glob("people*.jsonl"))))
        return (2 if c["hold"] else 0), c, [], [c["hold"]] if c["hold"] else []
    if noun == "outreach":
        from .nodes import _read_jsonl, contacts_for
        from .outreach import draft_for
        role = _scored_role(a.role or "")
        c = contacts_for(role, _read_jsonl(sorted((packs_in() / "jobs/research").glob("people*.jsonl"))))
        return 0, {"drafts": [{"person": p["name"], **draft_for(p, role)} for p in c["people"]], "sent": False}, [], []
    if noun == "verify":
        from .panel import verify
        from docx import Document
        docx = packs_out() / "deliverables" / "adhoc" / (a.role or "") / "CLEAN.docx"
        if not a.role:
            raise Usage("--role required")
        if not docx.is_file():
            return 2, {"status": "HOLD", "reason": "build the resume first"}, [], ["HOLD:NO_CLEAN"]
        text = "\n".join(p.text for p in Document(str(docx)).paragraphs)
        v = verify(a.role, [("adhoc", text)], mode=a.mode or "auto")
        return (0 if v["status"] == "PASS" else 2), v, [], []
    if noun == "kpi":
        return 0, kpi.compute(a.week or "current"), [], []
    if noun == "ledger":
        if not a.name or a.name not in ledger.NAMES:
            raise Usage("--name must be one of " + ",".join(ledger.NAMES))
        if verb == "append":
            try:
                row = json.loads(a.data or "")
            except json.JSONDecodeError as e:
                raise Usage(f"--data must be JSON: {e}") from e
            return 0, {"row": ledger.append(a.name, row)}, [], []
        return 0, {"rows": ledger.read(a.name)}, [], []
    if noun == "validate":
        if verb == "research":
            r = validate.research(Path(a.__dict__["in"] or packs_in() / "jobs/research"))
            r["count"] = r.get("rows")
        elif verb == "shortlist":
            r = validate.shortlist(packs_out() / "jobs")
        else:
            if not a.dir:
                raise Usage("--dir required")
            r = validate.pack(Path(a.dir), a.run, Path(a.ledger) if a.ledger else None)
        return (0 if r["ok"] else 1), r, [], []
    if noun == "lint":
        if not a.path:
            raise Usage("--path required")
        r = lint.check_path(Path(a.path))
        return (0 if r["status"] == "PASS" else 1), r, [], []
    if noun == "doctor":
        from .llm import FlashModelError, check_model
        try:
            check_model(os.environ.get("JL_LLM_MODEL"))
            llm = "stub" if os.environ.get("JL_LLM_MODE") == "stub" else ("configured" if os.environ.get("JL_LLM_BASE_URL") else "missing")
        except FlashModelError:
            llm = "FAIL:flash_model"
        tr = {b: ("local" if shutil.which(b) else "ssh" if os.environ.get("JL_GATE_HOST") else "none") for b in ("rig-s1gate", "jev-image")}
        if os.environ.get("JL_GATE_MODE") == "offline":
            tr = {k: "offline" for k in tr}
        data = {"install": "ok", "llm": llm, "gate_transports": tr, "windmill": "optional",
                "linkedin_identity": "checked by the Aside routine", "linkedin_batch3": "pending"}
        return (1 if llm.startswith("FAIL") else 0), data, [], []
    if noun == "tunnel":
        pidf = packs_out() / "ledger" / ".tunnel.pid"
        if verb == "stop":
            if pidf.is_file():
                try:
                    _kill(int(pidf.read_text()))
                except Exception:
                    pass
                pidf.unlink()
            return 0, {"tunnel": "stopped"}, [], []
        host = os.environ.get("JL_GATE_HOST")
        if not host:
            return 4, {"tunnel": "blocked", "reason": "JL_GATE_HOST unset"}, [], []
        if not shutil.which("ssh"):
            return 4, {"tunnel": "blocked", "reason": "ssh not found on PATH (install OpenSSH client)"}, [], ["BLOCKED:NO_SSH"]
        p = subprocess.Popen(["ssh", "-N", "-L", "5001:127.0.0.1:5001", host])
        pidf.parent.mkdir(parents=True, exist_ok=True)
        pidf.write_text(str(p.pid))
        return 0, {"tunnel": "started", "pid": p.pid}, [], []
    if noun == "update":
        dest = os.environ.get("ASIDE_SKILLS_DIR")
        if not dest:
            return 4, {"reason": "ASIDE_SKILLS_DIR unset"}, [], []
        copied = []
        for s in sorted((REPO / "skills").iterdir()):
            if s.is_dir():
                shutil.copytree(s, Path(dest) / s.name, dirs_exist_ok=True); copied.append(s.name)
        return 0, {"copied": copied}, [], []
    raise Usage("unknown command")


def main(argv: list[str] | None = None) -> int:
    load_dotenv()
    argv = list(sys.argv[1:] if argv is None else argv)
    as_json = "--json" in argv
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(HELP); return 0
    noun = argv[0]
    verb = argv[1] if len(argv) > 1 and not argv[1].startswith("--") else ""
    try:
        if noun not in COMMANDS or verb not in COMMANDS[noun]:
            raise Usage(f"unknown command: {noun} {verb}")
        try:
            a, extra = _parser(noun, verb).parse_known_args(argv[2:])
        except (argparse.ArgumentError, SystemExit) as e:
            raise Usage(str(e)) from e
        if extra:
            raise Usage(f"unknown flags {extra}")
        code, data, receipts, holds = run_cmd(noun, verb, a)
    except Usage as e:
        code, data, receipts, holds = 3, {"error": str(e)}, [], []
    except Exception as e:  # noqa: BLE001
        code, data, receipts, holds = 4, {"error": f"{type(e).__name__}: {e}"[:400]}, [], []
    env = envelope(noun, verb, code, data, receipts, holds)
    if as_json:
        print(json.dumps(env, indent=2, default=str))
    else:
        print(f"{noun} {verb}: exit {code}" + (f" ({data.get('error')})" if data.get("error") else ""))
    return code


if __name__ == "__main__":
    sys.exit(main())

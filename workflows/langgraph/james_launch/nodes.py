"""Graph nodes. Each returns a partial JLState update. No node sends or submits anything."""
from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

from . import packs_in, packs_out
from . import gates, kpi as kpimod, ledger, outreach, panel, resume, scoring, validate
from .lint import check_text
from .state import JLState

CATS = ("hiring-leader", "peer", "would-report-to-james", "recruiter")
RANK = {"FAIL": 4, "HOLD": 3, "DEFERRED": 2, "PASS": 1}


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60]


def _read_jsonl(paths) -> list[dict]:
    out = []
    for f in paths:
        for line in Path(f).read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    out.append({"_bad": line[:80]})
    return out


def discover(state: JLState) -> dict:
    rdir = Path(state["paths"]["research"])
    rows = _read_jsonl(sorted(p for p in rdir.glob("*.jsonl") if p.name.startswith(("slice-", "daily-"))))  # overrides file is a role row with a human recency_override flag
    applied = {(str(r.get("company", "")).lower(), str(r.get("req_id") or (r.get("value") or {}).get("req_id", "")).lower())
               for r in ledger.read("applied", Path(state["paths"]["ledger"]))}
    good, receipts, seen = [], [], set()
    for i, r in enumerate(rows):
        errs = ["json"] if "_bad" in r else validate.role_errors(r)
        if errs:
            rec = gates.simple_receipt("lint", "FAIL", run_id=state["run_id"], role="discover", nn=i, step="discover",
                                       artifact_id=str(r.get("id", f"row{i}")), data=json.dumps(r).encode(), detail=",".join(errs))
            receipts.append(rec["receipt_id"]); continue
        key = (str(r["company"]).lower(), str(r.get("req_id", "")).lower())
        if r["id"] in seen or (key in applied and key[1]):
            continue
        seen.add(r["id"]); good.append(r)
    sc = dict(state.get("status_counts", {}))
    if not good:
        sc["blocked"] = sc.get("blocked", 0) + 1
    return {"candidates": good, "receipts": receipts, "status_counts": sc}


def knockouts(state: JLState) -> dict:
    d = date.fromisoformat(state["date"])
    out = []
    for r in state.get("candidates", []):
        r = dict(r)
        age = (d - date.fromisoformat(r["posted_date"])).days
        if age > 30 and not r.get("recency_override"):
            r["knockout"] = f"stale posting ({age} days)"
        elif age > 14:
            r["recency"] = "soft"
        out.append(r)
    return {"candidates": out}


def score40(state: JLState) -> dict:
    people = _read_jsonl(sorted(Path(state["paths"]["research"]).glob("people*.jsonl")))
    return {"scored": scoring.score_roles(state.get("candidates", []), date.fromisoformat(state["date"]), people)}


def rank_select(state: JLState) -> dict:
    sel = scoring.select(state.get("scored", []), state["run_id"])
    jobs = Path(state["paths"]["jobs"])
    scoring.write_outputs(state.get("scored", []), sel, jobs)
    return {"selected": sel["selected"], "kpis": {**state.get("kpis", {}), "shortfall": sel["shortfall"]}}


def contacts_for(role: dict, people: list[dict]) -> dict:
    co = str(role.get("company", "")).lower()
    key = co.split()[0] if co else ""
    mine = [p for p in people if key and key in str(p.get("company", "")).lower()]
    cov = {c: sum(1 for p in mine if p.get("relationship") == c) for c in CATS}
    covered = [c for c in CATS if cov[c]]
    hold = None
    if len(mine) < 3 or len(covered) < 2:
        missing = [c for c in CATS if not cov[c]]
        hold = "HOLD:CONTACTS (missing: " + ", ".join(missing) + ")"
    return {"people": mine, "coverage": cov, "hold": hold}


def _deslop_ok(text: str) -> bool:
    import subprocess, sys
    try:
        return subprocess.run([sys.executable, str(gates.DESLOP), "--text", text], capture_output=True, timeout=60).returncode == 0
    except Exception:
        return False


def role_pipeline(state: JLState, role: dict, folder: Path, people: list[dict]) -> dict:
    run, rs = state["run_id"], slug(role["id"])
    rec_dir = folder / "receipts"
    items: dict[str, str] = {}
    holds: list[str] = []
    rlist: list[str] = []
    nn = 0

    def add(rec):
        nonlocal nn
        rlist.append("receipts/" + rec["receipt_id"].replace("|", "-") + ".json")
        nn += 1
        return rec

    # jd map
    must = role.get("must_haves") or []
    jd = ["# JD map " + role["id"], "", f"Company: {role['company']}", f"Title: {role['title']}", "", "## Must-haves"]
    jd += [f"- {m}" for m in must]
    (folder / "jd-map.md").write_text("\n".join(jd) + "\n", encoding="utf-8")
    if not must:
        holds.append(f"{role['id']}: HOLD:JD_TEXT"); items["jd"] = "HOLD"
    # resume
    res = resume.build(resume.spec_for(role), folder)
    fa = add(gates.simple_receipt("fact_audit", "PASS" if res["audit"]["ok"] else "HOLD", run_id=run, role=rs, nn=nn, step="tailor_resume",
                                  artifact_id=f"{rs}/CLEAN", data=res["clean_text"].encode(), detail=json.dumps(res["audit"]["issues"])[:400], dest_dir=rec_dir))
    items["fact_audit"] = fa["status"]
    if not res["audit"]["ok"]:
        holds.append(f"{role['id']}: HOLD:FACT_AUDIT {res['audit']['issues'][:3]}")
    # contacts
    c = contacts_for(role, people)
    if c["hold"]:
        holds.append(f"{role['id']}: {c['hold']}"); items["contacts"] = "HOLD"
    msgs_md = [f"# Messages for {role['company']} {role['title']}", "", "Drafts only. James sends these himself.", ""]
    people_out = []
    for p in c["people"]:
        m = outreach.draft_for(p, role)
        gm = outreach.gate_message(m["note"], _deslop_ok)
        s1 = add(gates.gate_run("s1gate", ["check", "outreach.first"], m["note"].encode(), run_id=run, role=rs, nn=nn,
                                step="draft_outreach", artifact_id=f"{rs}/note-{slug(p['name'])}", dest_dir=rec_dir))
        items[f"note-{slug(p['name'])}"] = "FAIL" if gm["status"] == "FAIL" else s1["status"]
        people_out.append({**p, "messages": m, "deslop": gm["status"]})
        msgs_md += [f"## {p['name']} ({p.get('title', '')}, {p.get('relationship')})", "", f"Note: {m['note']}", "", f"DM: {m['dm']}", ""]
        if m["recommendation_ask"]:
            msgs_md += [f"Recommendation ask: {m['recommendation_ask']}", ""]
    (folder / "contacts.json").write_text(json.dumps({"role_id": role["id"], "people": people_out, "coverage": c["coverage"]}, indent=2), encoding="utf-8")
    (folder / "messages.md").write_text("\n".join(msgs_md) + "\n", encoding="utf-8")
    # panel (skipped when fact audit failed)
    if res["audit"]["ok"]:
        jev = lambda t: jev_medians(t, run, rs, rec_dir)  # noqa: E731
        jm = add(gates.gate_run("jev_median3", ["check", "resume.screen"], res["clean_text"].encode(), run_id=run, role=rs, nn=nn,
                                step="mirofish_verify", artifact_id=f"{rs}/CLEAN", dest_dir=rec_dir))
        v = panel.verify(role["id"], [(fa["artifact_sha256"][:12], res["clean_text"])], jev=jev, receipts=list(rlist))
        panel.write_verdict(v, folder)
        items["panel"] = "DEFERRED" if v["status"].startswith("DEFERRED") else v["status"]
        items["jev"] = jm["status"]
        if v["status"] != "PASS":
            holds.append(f"{role['id']}: {v['status']}")
    else:
        v = {"status": "HOLD", "mode": "none"}
    status = max(items.values(), key=lambda s: RANK.get(s, 2)) if items else "PASS"
    packet = [f"# Packet: {role['company']} {role['title']}", "", f"Location: {role.get('location', '')}",
              f"Apply with: {'CLEAN.docx' if res['clean'] else 'not ready (fact audit hold)'}", f"Resume render: {res['render']['render']}",
              f"Panel verdict: {v['status']} (see verdict.json; simulated panel, not a hiring probability)", f"Status: {status}"]
    (folder / "packet.md").write_text("\n".join(packet) + "\n", encoding="utf-8")
    return {"status": status, "holds": holds, "receipts": rlist, "items": items, "folder": str(folder)}


def roles(state: JLState) -> dict:
    by = {r["id"]: r for r in state.get("scored", [])}
    people = _read_jsonl(sorted(Path(state["paths"]["research"]).glob("people*.jsonl")))
    base = Path(state["paths"]["deliverables"]) / state["run_id"]
    packs, holds, recs = {}, [], []
    for i, rid in enumerate(state.get("selected", []), 1):
        role = by[rid]
        folder = base / f"{i:02d}-{slug(rid)}"
        folder.mkdir(parents=True, exist_ok=True)
        try:
            out = role_pipeline(state, role, folder, people)
        except Exception as e:  # one role failing never blocks another
            out = {"status": "HOLD", "holds": [f"{rid}: HOLD:ERROR {str(e)[:120]}"], "receipts": [], "folder": str(folder)}
        packs[rid] = out
        holds += out["holds"]; recs += out["receipts"]
    return {"role_packs": packs, "holds": holds, "receipts": recs}


def kpi(state: JLState) -> dict:
    k = kpimod.compute("current", Path(state["paths"]["ledger"]))
    return {"kpis": {**state.get("kpis", {}), **k}}


def pack(state: JLState) -> dict:
    base = Path(state["paths"]["deliverables"]) / state["run_id"]
    base.mkdir(parents=True, exist_ok=True)
    rp = state.get("role_packs", {})
    counts = {"READY": 0, "HOLD": 0, "DEFERRED": 0, "FAIL": 0}
    by = {r["id"]: r for r in state.get("scored", [])}
    lines = []
    for i, rid in enumerate(state.get("selected", []), 1):
        st = rp.get(rid, {}).get("status", "HOLD")
        lab = "READY" if st == "PASS" else st
        counts[lab] = counts.get(lab, 0) + 1
        r = by[rid]
        lines.append(f"| {i} | {r['company']} | {r['title']} | {r.get('location', '')} | {r['composite_fit']:.1f} | {r['tier']} | {lab} | {'CLEAN.docx' if lab != 'FAIL' else '-'} |")
    k = state.get("kpis", {})
    md = [f"# Job launch pack {state['run_id']}",
          f"READY {counts['READY']} | HOLD {counts['HOLD']} | DEFERRED {counts['DEFERRED']} | FAIL {counts['FAIL']}", ""]
    if all(v.get("items", {}).get("jev") in (None, "DEFERRED") for v in rp.values()):
        md.append("UNVERIFIED: run from a machine with gate access or set JL_GATE_HOST"); md.append("")
    md += ["## Roles ranked", "| # | Company | Title | Location | Fit | Tier | Status | Apply with |", "|---|---|---|---|---|---|---|---|", *lines, "",
           f"Shortfall: {k.get('shortfall', 0)} (tier C never fills by default)", "", "## Holds (exact missing receipt)"]
    md += [f"- {h}" for h in state.get("holds", [])] or ["- none"]
    md += ["", "## KPI", f"Interviews this week {k.get('interviews', 0)} of 2 | touches {k.get('touches', 0)} | applications {k.get('applications', 0)} | "
           f"response rate {k.get('response_rate', 0)} percent | networking {k.get('networking_share', 0)} percent", "", "## What James does today"]
    n = 1
    for rid in state.get("selected", []):
        if rp.get(rid, {}).get("status") != "FAIL":
            md.append(f"{n}. Review {by[rid]['company']} {by[rid]['title']} packet.md and messages.md; send notes yourself."); n += 1
    text = "\n".join(md) + "\n"
    text = text.replace("\u2014", "-")
    (base / "PACK.md").write_text(text, encoding="utf-8")
    sc = dict(state.get("status_counts", {}))
    sc.update({k2.lower(): v for k2, v in counts.items()})
    return {"status_counts": sc}


def _median3(rubric: str, text: str, run: str, role: str, rec_dir: Path | None) -> float | None:
    """gate_median3: cache-clear then check, three times; median of table grades. Unavailable or DEFERRED -> None."""
    import os, shutil, statistics, subprocess, tempfile
    binary = shutil.which("rig-s1gate")
    if os.environ.get("JL_GATE_MODE") == "offline" or not binary:
        return None
    data = text.encode()
    subject = f"{role}/CLEAN:{gates.sha(data)[:12]}"
    grades = []
    with tempfile.NamedTemporaryFile("wb", suffix=".txt", delete=False) as fh:
        fh.write(data); tf = fh.name
    try:
        for i in range(3):
            subprocess.run([binary, "cache-clear", rubric], capture_output=True, timeout=60)
            rec = gates.gate_run("s1gate", ["check", rubric, "--file", tf, "--json"], data, run_id=run, role=role, nn=90 + i,
                                 step=f"jev_median3:{rubric}", artifact_id=f"{role}/CLEAN", dest_dir=rec_dir)
            if rec["status"] == "DEFERRED":
                return None
            try:
                j = json.loads(rec.get("_stdout") or rec["stdout_excerpt"])
            except Exception:
                return None
            t = j.get("table") if isinstance(j.get("table"), dict) else {}
            g = next((x for x in (j.get("table_grade"), t.get("grade"), j.get("grade")) if x is not None), None)
            if g is None:
                return None
            grades.append(float(g))
    finally:
        Path(tf).unlink(missing_ok=True)
    return statistics.median(grades)


def jev_medians(text: str, run: str, role: str, rec_dir: Path | None = None) -> list:
    return [_median3("resume.screen", text, run, role, rec_dir), _median3("resume.recruiter", text, run, role, rec_dir)]


def business_days_between(a: date, b: date) -> int:
    """Business days after a up to and including b."""
    from datetime import timedelta
    n, d = 0, a
    while d < b:
        d += timedelta(days=1)
        if d.weekday() < 5:
            n += 1
    return n


FOLLOWUP_DAYS = 6


def followup(state: JLState) -> dict:
    """Draft one bump per touch 6+ business days old with no reply; gate with deslop and Jev followup.note. Never sends."""
    led = Path(state["paths"]["ledger"])
    today = date.fromisoformat(state["date"])
    touches, replies = ledger.read("touches", led), ledger.read("replies", led)

    def tkey(t):
        v = t.get("value") or {}
        return str(t.get("touch_id") or v.get("touch_id") or ""), str(t.get("person") or v.get("person") or "")

    answered_ids = set()
    answered_people = set()
    for r in replies:
        v = r.get("value") or {}
        tid = r.get("touch_id") or v.get("touch_id")
        if tid:
            answered_ids.add(str(tid))
        person = r.get("person") or v.get("person")
        if person:
            answered_people.add((str(r.get("role_id", "")), str(person)))
    base = Path(state["paths"]["deliverables"]) / state["run_id"] / "followups"
    rec_dir = base / "receipts"
    out, recs = [], []
    for i, t in enumerate(touches):
        v = t.get("value") or {}
        sent = t.get("sent_at") or v.get("sent_at")
        if not sent:
            continue
        try:
            sd = date.fromisoformat(str(sent)[:10])
        except ValueError:
            continue
        tid, person = tkey(t)
        if business_days_between(sd, today) < FOLLOWUP_DAYS:
            continue
        if (tid and tid in answered_ids) or (person and (str(t.get("role_id", "")), person) in answered_people):
            continue
        first = person.split()[0] if person else "there"
        co = t.get("company") or v.get("company") or "your team"
        note = f"Hi {first}, following up on my note about the role at {co}. Happy to share more on my airport operations work if useful."
        rs = slug(f"{t.get('role_id', 'role')}-{person or tid or i}")
        dg = gates.gate_run("deslop", [], note.encode(), run_id=state["run_id"], role=rs, nn=0, step="followup",
                            artifact_id=f"{rs}/bump", dest_dir=rec_dir)
        jv = gates.gate_run("s1gate", ["check", "followup.note"], note.encode(), run_id=state["run_id"], role=rs, nn=1,
                            step="followup", artifact_id=f"{rs}/bump", dest_dir=rec_dir)
        lint_ok = not check_text(note)
        status = "FAIL" if (dg["status"] == "FAIL" or not lint_ok) else jv["status"]
        out.append({"touch_id": tid, "person": person, "role_id": t.get("role_id", ""), "sent_at": str(sent)[:10],
                    "business_days": business_days_between(sd, today), "note": note, "status": status,
                    "receipts": [dg["receipt_id"], jv["receipt_id"]], "sent": False})
        recs += [dg["receipt_id"], jv["receipt_id"]]
    if out:
        base.mkdir(parents=True, exist_ok=True)
        (base / "followups.json").write_text(json.dumps(out, indent=2, sort_keys=True), encoding="utf-8")
        md = ["# Follow-up bumps (drafts; James sends these himself)", ""]
        for f in out:
            md += [f"## {f['person'] or f['touch_id']} ({f['role_id']}), {f['business_days']} business days, {f['status']}", "", f["note"], ""]
        (base / "messages.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return {"receipts": recs, "kpis": {**state.get("kpis", {}), "followups_due": len(out)}}

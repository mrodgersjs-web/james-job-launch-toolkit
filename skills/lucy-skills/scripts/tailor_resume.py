#!/usr/bin/env python3
"""lucy-skills resume tailor (Lucy A1/A2 on a registered lane master).

Changes ONLY three things, then proves nothing else moved:
  1. LinkedIn URL -> current owner URL (contact fix, not a claim)
  2. headline/title line (paragraph 2) -> posting-family target title (Lucy A1: first thing recruiters read)
  3. CORE COMPETENCIES line -> appends posting must-have terms ONLY when an evidence line in the resume backs them (Lucy A2)
Everything else (employers, titles, dates, bullets, numbers) stays byte-identical; verified after save.

Usage:
  tailor_resume.py --lane ai_strategy_transformation|ai_adoption_enablement --headline "HEAD OF AI | ..." \
     --must "term1;term2;..." --out /abs/path/Mike-Rodgers-Company.docx
Prints JSON: {out, sha256, source_sha256, added_terms, skipped_terms, changed_paragraphs, text_path}
Exit 2 on registry hash drift, missing lane, or any unexpected paragraph change.
"""
import argparse, hashlib, json, re, sys
from pathlib import Path
from docx import Document

REGISTRY = Path.home() / ".applypilot/resume-registry.json"
NEW_URL = "linkedin.com/in/mike-rodgers-ai"
OLD_URL_RX = re.compile(r"linkedin\.com/in/(mike-rodgers-14416414|mikerodgers)\b/?")

# term -> regex that must match somewhere in the ORIGINAL resume text (the evidence). No evidence, no term.
EVIDENCE = {
    "AI strategy": r"AI strategy|enterprise AI strategy",
    "AI governance": r"governed AI|governance",
    "responsible AI": r"governed AI operating model|fail-closed gate",
    "AI operating model": r"AI operating model",
    "AI adoption": r"AI adoption|adoption",
    "AI enablement": r"enablement",
    # 2026-09-22: 'adoption' alone is NOT evidence of change management (independent review caught it on the deployment lane)
    "change management": r"change management|operating-model change",
    "digital transformation": r"transformation",
    "executive stakeholder management": r"C-suite|executive stakeholders",
    "customer-facing delivery": r"customer-embedded|customer-side|embedded with",
    "business value quantification": r"\$\d+M in operating-expense|\$\d+M in (first-year )?revenue|revenue model",
    "C-suite advisory": r"C-suite",
    "AI roadmap": r"roadmap",
    "healthcare": r"Health|hospital",
    "digital health": r"digital health",
    "telehealth": r"telehealth|teletriage",
    "clinical workflows": r"clinical requirements|emergency department",
    "program management": r"Project Management|project management",
    "portfolio management": r"PORTFOLIO|portfolio",
    "M&A integration": r"post-acquisition integration|acquired business",
    "budget ownership": r"\$27M operating budgets",
    "cross-functional leadership": r"cross-functional team",
    "team leadership": r"30-person",
    "Lean Six Sigma": r"Six Sigma",
    "process improvement": r"Continuous Improvement|value-stream",
    "operational excellence": r"Lean|value-stream",
    "agentic AI": r"multi-agent orchestration|agent orchestration",
    "multi-agent systems": r"multi-agent",
    "LLM applications": r"LLM application",
    "generative AI": r"LLM application|retrieval-augmented",
    "retrieval-augmented generation": r"retrieval-augmented generation",
    "AI evaluation": r"evaluation harnesses",
    "human-in-the-loop": r"human-in-the-loop",
    "workflow automation": r"workflow automation",
    "data readiness": r"data-readiness",
    "competitive intelligence": r"competitive intelligence",
    "venture investment": r"venture",
    "innovation strategy": r"innovation",
    "product roadmaps": r"product roadmaps",
    "revenue growth": r"revenue",
    "Python": r"Python",
    "SQL": r"\bSQL\b",
}

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def set_para_text(par, text):
    runs = par.runs
    if not runs:
        par.add_run(text); return
    runs[0].text = text
    for r in runs[1:]:
        r.text = ""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lane", required=True)
    ap.add_argument("--headline", required=True)
    ap.add_argument("--must", default="")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    reg = json.loads(REGISTRY.read_text())
    src = (reg.get("sources") or {}).get(a.lane)
    if not src or not src.get("path"):
        print(json.dumps({"error": f"lane {a.lane} not in registry"})); sys.exit(2)
    if sha(src["path"]) != src.get("sha256"):
        print(json.dumps({"error": "registry hash drift", "lane": a.lane, "registry": src.get("sha256"), "disk": sha(src["path"])})); sys.exit(2)
    d = Document(src["path"])
    before = [p.text for p in d.paragraphs]
    full = "\n".join(before)
    changed = {}
    # 1 URL
    for i, p in enumerate(d.paragraphs):
        if OLD_URL_RX.search(p.text):
            set_para_text(p, OLD_URL_RX.sub(NEW_URL, p.text)); changed[i] = "linkedin_url"
    # 2 headline = first non-empty paragraph after the contact line (the one carrying the email)
    contact = next(i for i, p in enumerate(d.paragraphs) if "@" in p.text)
    hi = next(i for i in range(contact + 1, len(d.paragraphs)) if d.paragraphs[i].text.strip())
    set_para_text(d.paragraphs[hi], a.headline.strip()); changed[hi] = "headline"
    # 3 competencies: lanes A/C have a CORE COMPETENCIES section (comma list); the deployment lane has a
    # ' · '-separated keyword line directly under the headline instead.
    cc = [i for i, p in enumerate(d.paragraphs) if p.text.strip() == "CORE COMPETENCIES"]
    if cc:
        ci, sep = cc[0] + 1, ", "
    else:
        ci = next(i for i in range(hi + 1, len(d.paragraphs)) if d.paragraphs[i].text.strip())
        sep = " \u00b7 "
        if sep.strip() not in d.paragraphs[ci].text:
            print(json.dumps({"error": "no competencies line found", "lane": a.lane})); sys.exit(2)
    comp = d.paragraphs[ci].text.rstrip().rstrip(".")
    added, skipped = [], []
    for term in [t.strip() for t in a.must.split(";") if t.strip()]:
        key = next((k for k in EVIDENCE if k.lower() == term.lower() or k.lower() in term.lower() or term.lower() in k.lower()), None)
        if not key or not re.search(EVIDENCE[key], full, re.I):
            skipped.append(term); continue
        if key.lower() in comp.lower() or term.lower() in comp.lower():
            continue
        label = term if len(term) <= 40 else key
        comp += sep + label; added.append(label)
    if added:
        set_para_text(d.paragraphs[ci], comp + ("." if sep == ", " else "")); changed[ci] = "core_competencies"
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    d.save(out)
    # verify: reopen, only expected paragraphs differ
    d2 = Document(out); after = [p.text for p in d2.paragraphs]
    if len(after) != len(before):
        print(json.dumps({"error": "paragraph count changed"})); sys.exit(2)
    unexpected = [i for i, (b, x) in enumerate(zip(before, after)) if b != x and i not in changed]
    if unexpected:
        print(json.dumps({"error": "unexpected paragraph change", "idx": unexpected})); sys.exit(2)
    # proofread gate 1: style-aware empty bullets. Julie's proof_read keys on <w:numPr> only, so an empty
    # 'List Bullet'-STYLED paragraph (how lanes A/C make bullets) slips through it (found 2026-09-22).
    empty_bullets = [i for i, p in enumerate(d2.paragraphs)
                     if not p.text.strip() and ("list" in (p.style.name or "").lower() or p._p.find('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}numPr') is not None)]
    # proofread gate 2: reuse Julie's deterministic proof_read (DOUBLE_SPACE, DOUBLED_WORD, numPr EMPTY_BULLET, ...)
    julie = Path.home() / "Developer/rig-intelligence/platform/julie-recruiting/scripts/julie-resume-tailor.py"
    julie_findings = None
    if julie.exists():
        import importlib.util, zipfile
        spec = importlib.util.spec_from_file_location("julie_tailor", julie); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        julie_findings = mod.proof_read(zipfile.ZipFile(out).read("word/document.xml").decode("utf8"))
    if empty_bullets or julie_findings:
        print(json.dumps({"error": "proofread failed", "empty_styled_bullets": empty_bullets, "julie_proof_read": julie_findings, "out": str(out)})); sys.exit(2)
    txt = out.with_suffix(".txt"); txt.write_text("\n".join(after))
    res = {"out": str(out), "sha256": sha(out), "source_lane": a.lane, "source_sha256": src["sha256"],
           "proofread": {"styled_empty_bullets": 0, "julie_proof_read": "clean" if julie_findings == [] else "not_run"},
           "added_terms": added, "skipped_terms_no_evidence": skipped,
           "changed_paragraphs": {str(k): v for k, v in sorted(changed.items())},
           "headline": after[hi], "text_path": str(txt)}
    (out.parent / "edits.json").write_text(json.dumps(res | {"before": {str(k): before[k] for k in changed}, "after": {str(k): after[k] for k in changed}}, indent=1))
    print(json.dumps(res))

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Build a tailored resume pair for one role from the v22 master.

Usage:
    python3 packs/templates/build_role_resume.py --spec <role-spec.json> --outdir <dir>

Writes <outdir>/REVIEW-RED.docx (every master line in black, proposed ideal-candidate
example lines in red CC0000 marked UNCONFIRMED) and <outdir>/CLEAN.docx (sourced lines
only), plus <outdir>/fact-audit.json (the deterministic fact audit of CLEAN) and
<outdir>/lint.json. This is the 1000x ideal-candidate method Mike Rodgers used for his
own FDE resume: start from the candidate's own Word file so formatting is identical,
keep original lines black, add ideal examples in red for the candidate to replace with
his real example, and never let an unconfirmed line reach CLEAN.

Spec format (JSON):
{
  "role_id": "europcar-fox-jr115864",
  "headline": "...", "tagline": "...", "summary_title": "...", "summary_intro": "...",
  "summary_bullets": [{"label": "P&L results:", "text": "..."}],
  "skills": {"Operations & Finance": "...", "Fleet & Revenue": "...", "People & Labor": "...",
             "Systems & Tools": "...", "Tooling": "..."},
  "roles": [
    {"match": "Managing Director \t Sep 2023", "title": "Managing Director", "dates": "Sep 2023 – Sep 2026",
     "company_line": "Avis Budget Group ... · Denver, Colorado",
     "bullets": [{"label": "Scope:", "text": "..."}],
     "omit": false}
  ],
  "red_lines": [
    {"after_role": "Managing Director", "label": "Ideal example", "text": "...", "depends_on": "Q1"}
  ]
}
"""
from __future__ import annotations

import argparse
import copy
import json
import re
import sys
from pathlib import Path

from docx import Document
from docx.shared import RGBColor
from docx.text.paragraph import Paragraph

HERE = Path(__file__).resolve().parent
MASTER = HERE / "James-Loehr-Resume-v22.docx"
FACTS = HERE.parent / "facts" / "james-facts.json"
RED = RGBColor(0xCC, 0x00, 0x00)

BANNED = ["pushed out", "aligned", "20+ years", "25+ years", "currently at avis",
          "currently employed by avis"]
EM_DASH = "\u2014"


def set_text(par: Paragraph, text: str) -> None:
    runs = par.runs
    if not runs:
        par.add_run(text)
        return
    runs[0].text = text
    for r in runs[1:]:
        r._element.getparent().remove(r._element)


def set_labelled(par: Paragraph, label: str | None, text: str, red: bool = False) -> None:
    """Write a labelled bullet: bold label run + text run, keeping the paragraph style."""
    runs = par.runs
    if len(runs) >= 2:
        runs[0].text = (label + " ") if label else ""
        runs[1].text = text
        for r in runs[2:]:
            r._element.getparent().remove(r._element)
        targets = runs[:2]
    else:
        for r in runs:
            r._element.getparent().remove(r._element)
        targets = [par.add_run((label + " ") if label else ""), par.add_run(text)]
        targets[0].bold = bool(label)
    if red:
        for r in targets:
            r.font.color.rgb = RED


def find_par(d: Document, startswith: str) -> Paragraph:
    for p in d.paragraphs:
        if p.text.startswith(startswith):
            return p
    raise KeyError(startswith)


def role_blocks(d: Document):
    """Return [(header_par, company_par, [bullet_pars])] for every Experience role, in order."""
    pars = d.paragraphs
    start = next(i for i, p in enumerate(pars) if p.text.strip() == "EXPERIENCE")
    end = next(i for i, p in enumerate(pars) if p.text.strip() == "EDUCATION")
    blocks = []
    i = start + 1
    while i < end:
        p = pars[i]
        if p.style.name == "div_document_singlecolumn" or p.text.startswith("Multi-Unit Manager"):
            hdr = p
            company = pars[i + 1] if i + 1 < end and pars[i + 1].style.name == "span_paddedline" else None
            j = i + (2 if company is not None else 1)
            bullets = []
            while j < end and pars[j].style.name == "ul_li":
                bullets.append(pars[j])
                j += 1
            blocks.append((hdr, company, bullets))
            i = j
        else:
            i += 1
    return blocks


def remove(par: Paragraph) -> None:
    par._element.getparent().remove(par._element)


def insert_after(anchor: Paragraph, template: Paragraph, label: str | None, text: str, red: bool = False) -> Paragraph:
    el = copy.deepcopy(template._element)
    anchor._element.addnext(el)
    par = Paragraph(el, anchor._parent)
    set_labelled(par, label, text, red=red)
    return par


def allowed_numbers(facts_path: Path) -> set[str]:
    d = json.loads(facts_path.read_text(encoding="utf-8"))
    blob = " ".join(f["value"] for f in d["facts"] if f.get("confirmed"))
    blob += " 2008 2009 2010 2011 2012 2013 2014 2015 2016 2017 2018 2019 2020 2021 2022 2023 2024 2025 2026 2005 1998 2007"
    phone = re.sub(r"[^0-9]", " ", str(d.get("contact", {}).get("phone", "")))
    blob += " " + " ".join(n for n in phone.split() if n)
    return set(re.findall(r"\d[\d,\.]*", blob))


def audit_text(text: str, allowed: set[str]) -> dict:
    issues = []
    if "[" in text or "]" in text:
        issues.append({"type": "bracket", "detail": "square bracket present"})
    low = text.lower()
    for b in BANNED:
        if b in low:
            issues.append({"type": "banned", "detail": b})
    if EM_DASH in text:
        issues.append({"type": "em_dash", "detail": "em dash present"})
    for tok in re.findall(r"\d[\d,\.]*\d|\d", text):
        norm = tok.rstrip(".,")
        parts = re.split(r"[,\.]", norm)
        if norm not in allowed and not all(p in allowed for p in parts if p):
            issues.append({"type": "number", "detail": tok})
    return {"ok": not issues, "issues": issues}


def build(spec: dict, outdir: Path) -> dict:
    outdir.mkdir(parents=True, exist_ok=True)
    results = {}
    for mode in ("REVIEW-RED", "CLEAN"):
        d = Document(str(MASTER))
        set_text(find_par(d, "MANAGING DIRECTOR |"), spec["headline"])
        set_text(find_par(d, "Travel, Mobility & Hospitality"), spec["tagline"])
        set_text(find_par(d, "Managing Director | Multi-Unit & Airport Operations | P&L, Fleet & Revenue Management | Founder"), spec["summary_title"])
        set_text(find_par(d, "Operating leader who builds teams"), spec["summary_intro"])
        skills_idx = next(i for i, p in enumerate(d.paragraphs) if p.text.strip() == "SKILLS")
        intro = find_par(d, spec["summary_intro"][:30])
        intro_idx = next(i for i, p in enumerate(d.paragraphs) if p._element is intro._element)
        sum_bullets = [p for p in d.paragraphs[intro_idx + 1:skills_idx] if p.style.name == "ul_li"]
        template_bullet = sum_bullets[0]
        for p in sum_bullets:
            remove(p)
        prev = intro
        for b in spec["summary_bullets"]:
            prev = insert_after(prev, template_bullet, b.get("label"), b["text"])
        skills_map = spec.get("skills", {})
        for p in d.paragraphs:
            if p.style.name == "ul_li" and ":" in p.text[:40]:
                head = p.text.split(":")[0].strip()
                if head in skills_map:
                    set_labelled(p, head + ":", skills_map[head])
        blocks = role_blocks(d)
        by_title = {}
        for hdr, company, bullets in blocks:
            title = hdr.text.split("\t")[0].strip()
            by_title.setdefault(title, []).append((hdr, company, bullets))
        used = set()
        for r in spec["roles"]:
            cands = by_title.get(r["match"].split("\t")[0].strip()) or []
            target = None
            for c in cands:
                if id(c[0]) not in used:
                    target = c
                    break
            if target is None:
                continue
            used.add(id(target[0]))
            hdr, company, bullets = target
            if r.get("omit"):
                remove(hdr)
                if company is not None:
                    remove(company)
                for b in bullets:
                    remove(b)
                continue
            set_text(hdr, f"{r['title']} \t {r['dates']}")
            if company is not None and r.get("company_line"):
                set_text(company, r["company_line"])
            template = bullets[0] if bullets else template_bullet
            anchor = company if company is not None else hdr
            for b in bullets:
                remove(b)
            prev = anchor
            for b in r.get("bullets", []):
                prev = insert_after(prev, template, b.get("label"), b["text"])
            if mode == "REVIEW-RED":
                for red in spec.get("red_lines", []):
                    if red.get("after_role") == r["match"]:
                        label = f"IDEAL EXAMPLE (UNCONFIRMED{', depends on ' + red['depends_on'] if red.get('depends_on') else ''}):"
                        prev = insert_after(prev, template, label, red["text"], red=True)
        out = outdir / f"{mode}.docx"
        d.save(str(out))
        results[mode] = str(out)
    # audit CLEAN text
    clean = Document(results["CLEAN"])
    text = "\n".join(p.text for p in clean.paragraphs[2:])  # skip name and contact line
    allowed = allowed_numbers(FACTS)
    audit = audit_text(text, allowed)
    (outdir / "fact-audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    (outdir / "lint.json").write_text(json.dumps({"em_dashes": text.count(EM_DASH)}, indent=2), encoding="utf-8")
    results["fact_audit"] = audit
    return results


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--outdir", required=True)
    a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
    res = build(spec, Path(a.outdir))
    print(json.dumps(res, indent=2))
    return 0 if res["fact_audit"]["ok"] else 2


if __name__ == "__main__":
    sys.exit(main())

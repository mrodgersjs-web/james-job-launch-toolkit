#!/usr/bin/env python3
"""Set the Founder role header and company line to the same styles as the other role headers.

Why: build_v22.py inserted the new Founder block by copying the EXPERIENCE section heading, so
both lines carried the section-title style (bold). This script corrects any DOCX built from that
master (the v22 master itself and every CLEAN/REVIEW-RED in a packet) without touching text.
"""
import sys
from pathlib import Path
from docx import Document

def fix(path: Path) -> bool:
    d = Document(str(path))
    pars = d.paragraphs
    changed = False
    for i, p in enumerate(pars):
        if p.text.startswith("Founder \t") and p.style.name == "div_document_div_sectiontitle":
            p.style = d.styles["div_document_singlecolumn"]
            for r in p.runs:
                r.bold = None
            if i + 1 < len(pars) and pars[i + 1].text.startswith("Loehr Impact Ventures"):
                pars[i + 1].style = d.styles["span_paddedline"]
                for r in pars[i + 1].runs:
                    r.bold = None
            changed = True
    if changed:
        d.save(str(path))
    return changed

if __name__ == "__main__":
    n = 0
    for a in sys.argv[1:]:
        for p in ([Path(a)] if Path(a).is_file() else Path(a).rglob("*.docx")):
            if "v21" in p.name:
                continue
            if fix(p):
                n += 1
                print("fixed", p)
    print("fixed files:", n)

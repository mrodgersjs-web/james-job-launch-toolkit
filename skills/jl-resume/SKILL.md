---
name: jl-resume
description: Build the tailored resume pair for one role: REVIEW-RED.docx (master lines in black, ideal-candidate examples in red) and CLEAN.docx (sourced facts only), from the v22 master, with the deterministic fact audit. Use for "build the resume for <role>".
---

# jl-resume

Command: `uv run python -m james_launch resume build --role <id>` then `uv run python -m james_launch resume render --role <id>`. Under the hood: `packs/templates/build_role_resume.py --spec role-spec.json --outdir <role dir>`.

Rules: start from the v22 master so formatting is identical; headline uses the posting's exact title words then "Multi-Unit & Airport Operations | P&L, Fleet & Revenue Management"; summary 40 to 65 words leading with the posting's top outcome; Denver role 3 to 5 bullets chosen by phrase match to the must-haves in the posting's own vocabulary; hospitality roles add 1 to 2 Centerplate bullets; at least 60% of the posting's must-have phrases appear verbatim on page 1 where facts support them. REVIEW-RED carries up to 3 red ideal-example lines with bracketed figures, each marked with the open question it depends on (Q1 Express Assign numbers, Q2 certifications). CLEAN carries none of them.

Fact audit (deterministic, before CLEAN is written): every numeral, date, employer, title, system and certification in CLEAN must appear in a confirmed fact; any bracket fails; any banned phrase fails; an em dash fails. A failure writes HOLD:FACT_AUDIT with the offending spans and CLEAN is not written.

Done test: `fact-audit.json` says ok; 2 pages (3 only for hospitality roles with Centerplate bullets, stated in the packet); `jev-image` on the rendered pages returns the clean-resume label with probability 0.70 or more, receipt saved under the role's `receipts/`.

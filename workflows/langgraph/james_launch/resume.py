"""Resume build: reuse packs/templates/build_role_resume.py; fact audit gates CLEAN."""
from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from . import packs_in

_SPEC = importlib.util.spec_from_file_location("build_role_resume", packs_in() / "templates" / "build_role_resume.py")
brr = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(brr)

MASTER = brr.MASTER
FACTS = brr.FACTS


def fact_audit(text: str) -> dict:
    """Deterministic: every numeral in a confirmed fact; no brackets, banned phrases or em dashes."""
    return brr.audit_text(text, brr.allowed_numbers(FACTS))


def facts_index() -> dict:
    d = json.loads(FACTS.read_text(encoding="utf-8"))
    return {f["id"]: f for f in d["facts"] if f.get("confirmed")}


def spec_for(role: dict) -> dict:
    """A minimal fact-only spec for a role: headline from the posting title, Denver bullets from confirmed facts."""
    f = facts_index()
    title = str(role.get("title", "Operations Leader")).upper()
    title = "".join(ch for ch in title if not ch.isdigit())
    den = [f[k]["value"] for k in ("F-DEN-01", "F-DEN-02", "F-DEN-05") if k in f]
    return {
        "role_id": role["id"],
        "headline": f"{title} | MULTI-UNIT & AIRPORT OPERATIONS | P&L, FLEET & REVENUE MANAGEMENT",
        "tagline": "Travel, Mobility & Hospitality Operations",
        "summary_title": "Operations Leader | Multi-Unit & Airport Operations | P&L, Fleet & Revenue Management",
        "summary_intro": f.get("F-SUM-01", {}).get("value", "Operating leader."),
        "summary_bullets": [{"label": None, "text": v} for v in den[:3]] or [{"label": None, "text": "Operating leader."}],
        "skills": {},
        "roles": [{"match": "Managing Director \t Sep 2023", "title": "Managing Director", "dates": "Sep 2023 \u2013 Sep 2026",
                   "bullets": [{"label": None, "text": v} for v in den]}],
        "red_lines": [],
    }


def render(docx: Path) -> dict:
    """Record the render path honestly; never claim a render that did not happen."""
    try:
        import docx2pdf  # type: ignore
    except Exception:
        docx2pdf = None
    if docx2pdf is not None:
        pdf = docx.with_suffix(".pdf")
        try:
            docx2pdf.convert(str(docx), str(pdf))
            if pdf.exists():
                return {"render": "docx2pdf", "pdf": str(pdf), "status": "rendered"}
        except Exception:
            pass
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if soffice:
        try:
            p = subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", str(docx.parent), str(docx)],
                               capture_output=True, timeout=120)
            pdf = docx.with_suffix(".pdf")
            if p.returncode == 0 and pdf.exists():
                return {"render": "libreoffice", "pdf": str(pdf), "status": "rendered"}
        except Exception:
            pass
    return {"render": "not_rendered", "pdf": None, "status": "not_rendered"}


def build(spec: dict, outdir: Path) -> dict:
    """Build REVIEW-RED and CLEAN through the provisioned builder; if the audit fails, remove CLEAN.docx."""
    outdir.mkdir(parents=True, exist_ok=True)
    master_sha = brr_sha(MASTER)
    with tempfile.TemporaryDirectory() as td:
        res = brr.build(spec, Path(td))
        for name in ("REVIEW-RED.docx", "CLEAN.docx", "fact-audit.json", "lint.json"):
            if (Path(td) / name).exists():
                shutil.copy2(Path(td) / name, outdir / name)
    from docx import Document
    text = "\n".join(p.text for p in Document(str(outdir / "CLEAN.docx")).paragraphs[2:])
    audit = res["fact_audit"]
    out = {"audit": audit, "review_red": str(outdir / "REVIEW-RED.docx"), "clean": None, "clean_text": text,
           "status": "PASS" if audit["ok"] else "HOLD:FACT_AUDIT"}
    if audit["ok"]:
        out["clean"] = str(outdir / "CLEAN.docx")
        (outdir / "CLEAN.txt").write_text(text, encoding="utf-8")
        out["render"] = render(outdir / "CLEAN.docx")
    else:
        (outdir / "CLEAN.docx").unlink(missing_ok=True)
        out["render"] = {"render": "not_rendered", "pdf": None, "status": "not_rendered"}
    assert brr_sha(MASTER) == master_sha, "template changed"
    return out


def brr_sha(p: Path) -> str:
    import hashlib
    return hashlib.sha256(p.read_bytes()).hexdigest()

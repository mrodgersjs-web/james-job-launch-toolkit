import hashlib
import json

from james_launch import resume

V22 = "611b5b8e479826542d8c209cc183ae1b7b8f29f73b604d3a038e72fbb7b599ea"
from data_gates import needs_facts, needs_master, needs_research  # noqa: E402

@needs_facts
def test_invented_number():
    a = resume.fact_audit("Grew revenue 4,321 percent.")
    assert not a["ok"] and any(i["type"] == "number" for i in a["issues"])


@needs_facts
def test_bracket():
    assert not resume.fact_audit("Held [Six Sigma Green Belt].")["ok"]


@needs_facts
def test_unconfirmed_item():
    q = json.loads(resume.FACTS.read_text())["open_questions"][0]["bracket"]
    assert not resume.fact_audit(q)["ok"]


@needs_facts
def test_hold_on_bad_fact(tmp_path):
    spec = resume.spec_for({"id": "x", "title": "Director"})
    spec["summary_bullets"] = [{"label": None, "text": "Invented 7,777 vehicles."}]
    r = resume.build(spec, tmp_path)
    assert r["status"] == "HOLD:FACT_AUDIT" and not (tmp_path / "CLEAN.docx").exists()
    assert (tmp_path / "REVIEW-RED.docx").exists()


@needs_master
def test_clean_and_template_unchanged(tmp_path):
    r = resume.build(resume.spec_for({"id": "x", "title": "VP Operations"}), tmp_path)
    assert r["audit"]["ok"], r["audit"]
    assert (tmp_path / "CLEAN.docx").exists()
    assert r["render"]["render"] in ("not_rendered", "libreoffice", "docx2pdf")
    assert hashlib.sha256(resume.MASTER.read_bytes()).hexdigest() == V22


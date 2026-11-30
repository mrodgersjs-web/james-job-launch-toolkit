"""The fact-audit and dollar-lint rules against a synthetic fact base.

These run everywhere, including the public toolkit checkout where James's real fact base is absent,
so the skip markers in data_gates.py never leave a rule with no test behind it.
"""
import json
from pathlib import Path

import pytest

from james_launch import lint, resume

SAMPLE = Path(__file__).parent / "fixtures" / "facts-sample.json"


@pytest.fixture
def sample_facts(tmp_path, monkeypatch):
    root = tmp_path / "packs" / "facts"
    root.mkdir(parents=True)
    (root / "james-facts.json").write_text(SAMPLE.read_text())
    monkeypatch.setattr("james_launch.packs_in", lambda: tmp_path / "packs")
    monkeypatch.setattr(resume, "FACTS", root / "james-facts.json")
    lint._confirmed_dollars.cache_clear()
    yield json.loads(SAMPLE.read_text())
    lint._confirmed_dollars.cache_clear()


def test_confirmed_employer_figure_is_allowed(sample_facts):
    assert not [i for i in lint.check_text("Ran a $65-95M annual revenue operation.") if i["rule"] == "dollar"]


def test_pay_range_is_flagged_even_when_a_confirmed_figure_exists(sample_facts):
    assert [i for i in lint.check_text("His salary band was $65-95M.") if i["rule"] == "dollar"]


def test_unconfirmed_bracket_from_the_sample_is_rejected(sample_facts):
    assert not resume.fact_audit(sample_facts["open_questions"][0]["bracket"])["ok"]


def test_number_absent_from_the_sample_is_rejected(sample_facts):
    audit = resume.fact_audit("Ran a $77-88M annual revenue operation.")
    assert not audit["ok"] and any(i["type"] == "number" for i in audit["issues"])

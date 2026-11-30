from pathlib import Path

import pytest

from james_launch import lint

FIX = Path(__file__).parent / "fixtures"


@pytest.mark.parametrize("phrase", lint.BANNED)
def test_each_banned_phrase_fails(phrase):
    iss = lint.check_text(f"He was {phrase} in the role.")
    assert any(i["rule"] == "banned" and i["span"].lower() == phrase for i in iss)


def test_em_dash_fails():
    assert any(i["rule"] == "em_dash" for i in lint.check_text("one \u2014 two"))


def test_dollar_outward_fails_doc_ok():
    assert any(i["rule"] == "dollar" for i in lint.check_text("Earned $95K", outward=True))
    assert not lint.lint_text("Earned $95K", "doc")


def test_james_os_fails():
    assert any(i["rule"] == "james_os" for i in lint.check_text("see james-os folder"))


def test_unlabeled_95():
    assert any(i["rule"] == "unlabeled_95" for i in lint.check_text("95% likely to get hired"))
    assert not lint.check_text("95% composite. " + lint.DISCLAIMER)


@pytest.mark.parametrize("m", ["gemini-2.5-flash", "FLASH-x", "model-Flash"])
def test_flash_model_fails(m):
    assert lint.check_model(m)[0]["rule"] == "flash_model"


def test_fixtures_skipped():
    r = lint.check_path(FIX / "banned.md")
    assert r["status"] == "PASS" and r["skipped"]


def test_outward_file_fails(tmp_path):
    p = tmp_path / "messages.md"
    p.write_text("I was pushed out \u2014 sadly.")
    assert lint.check_path(p)["status"] == "FAIL"


def test_doc_kind_tolerates_banned(tmp_path):
    p = tmp_path / "AGENTS.md"
    p.write_text("Never say aligned.")
    assert lint.check_path(p)["status"] == "PASS"

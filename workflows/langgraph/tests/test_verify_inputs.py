"""Negative tests for bin/verify_inputs.py allowlist: exact set comparison."""
import importlib.util
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location("verify_inputs", Path(__file__).resolve().parents[3] / "bin" / "verify_inputs.py")
vi = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(vi)


def _tree(root: Path, names):
    for n in names:
        p = root / "skills/lucy-skills" / n
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("x")


def test_exact_tree_passes(tmp_path):
    _tree(tmp_path, vi.LUCY)
    vi.allowlist("skills/lucy-skills", vi.LUCY, root=tmp_path)


def test_missing_sub_skill_exits_1(tmp_path, capsys):
    _tree(tmp_path, [n for n in vi.LUCY if n != "sub-skills/resume.md"])
    with pytest.raises(SystemExit) as e:
        vi.allowlist("skills/lucy-skills", vi.LUCY, root=tmp_path)
    assert e.value.code == 1
    assert "missing skills/lucy-skills/sub-skills/resume.md" in capsys.readouterr().out


def test_unexpected_file_exits_1(tmp_path, capsys):
    _tree(tmp_path, vi.LUCY + ["sub-skills/extra.md"])
    with pytest.raises(SystemExit) as e:
        vi.allowlist("skills/lucy-skills", vi.LUCY, root=tmp_path)
    assert e.value.code == 1
    assert "unexpected skills/lucy-skills/sub-skills/extra.md" in capsys.readouterr().out

"""Exercise the same validator entry point used by the launch checklist."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2] / 'windmill'
FOLDER = Path('f/james_launch')


def run(root):
    return subprocess.run([sys.executable, str(ROOT / 'validate.py'), str(root)],
                          capture_output=True, text=True, check=False)


def test_committed_layout():
    result = run(ROOT)
    assert result.returncode == 0, result.stderr


def test_empty_scaffold(tmp_path):
    (tmp_path / 'f').mkdir()
    (tmp_path / 'wmill.yaml').write_text('nonDottedPaths: true\n')
    assert run(tmp_path).returncode == 0


@pytest.mark.parametrize(('old', 'new'), [
    ('enabled: false', 'enabled: true'),
    ('enabled: false', 'enabled: "false"'),
    ('0 0 7 * * 1-5', '0 7 * * 1-5'),
])
def test_reject_invalid_schedule(tmp_path, old, new):
    shutil.copytree(ROOT, tmp_path, dirs_exist_ok=True)
    item = tmp_path / FOLDER / 'weekday_morning.schedule.yaml'
    original = item.read_text()
    assert old in original
    item.write_text(original.replace(old, new))
    result = run(tmp_path)
    assert result.returncode == 1 and item.name in result.stderr


@pytest.mark.parametrize('relative', ['scripts/daily.script.yaml', 'scripts/weekly.script.lock',
                                      'artifact_gate__flow/flow.yaml', 'weekly.schedule.yaml'])
def test_missing_required_file(tmp_path, relative):
    shutil.copytree(ROOT, tmp_path, dirs_exist_ok=True)
    (tmp_path / FOLDER / relative).unlink()
    assert run(tmp_path).returncode == 1


def test_reject_extra_command(tmp_path):
    shutil.copytree(ROOT, tmp_path, dirs_exist_ok=True)
    item = tmp_path / FOLDER / 'scripts/daily.sh'
    item.write_text('echo unexpected\n' + item.read_text())
    assert run(tmp_path).returncode == 1

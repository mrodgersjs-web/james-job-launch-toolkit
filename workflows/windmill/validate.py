"""Validate a Windmill raw-sync tree offline. No script is executed."""

import argparse
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
PREFIX = Path('f/james_launch')
PROJECT = '/workspace/james-job-launch'
FLOWS = {'daily': ('daily', 'run start --stage all'),
         'weekly_review': ('weekly', 'kpi show'),
         'artifact_gate': ('artifact_gate', 'lint check --path packs/deliverables')}
SCHEDULES = {'weekday_morning': 'daily', 'weekly': 'weekly_review'}


def require(valid, where, reason):
    if not valid:
        raise ValueError(f'{where}: {reason}')


def document(path):
    try:
        data = yaml.safe_load(path.read_text(encoding='utf-8'))
    except yaml.YAMLError as exc:
        raise ValueError(f'{path}: invalid YAML: {exc}') from exc
    require(isinstance(data, dict), path, 'expected a YAML mapping')
    return data


def validate(root):
    config = document(root / 'wmill.yaml')
    require(config.get('nonDottedPaths') is True, 'wmill.yaml', 'nonDottedPaths must be true')
    tree = root / 'f'
    require(tree.is_dir(), tree, 'missing sync tree')
    actual = {p.relative_to(root) for p in tree.rglob('*') if p.is_file()}
    if not actual and root.resolve() != ROOT:
        return 'empty scaffold (no workspace assets)'
    folder = root / PREFIX
    expected = {PREFIX / 'folder.meta.yaml'}
    meta = document(folder / 'folder.meta.yaml')
    require({'summary', 'display_name', 'owners', 'extra_perms'} <= meta.keys(),
            'folder.meta.yaml', 'missing folder metadata')
    for flow, (script, args) in FLOWS.items():
        item = folder / (flow + '__flow') / 'flow.yaml'
        expected.add(item.relative_to(root))
        data = document(item)
        modules = data.get('value')
        target = {'type': 'script', 'path': f'f/james_launch/scripts/{script}', 'input_transforms': {}}
        require(isinstance(modules, dict) and modules == {'modules': [{'id': script, 'value': target}]},
                item, 'expected one local script reference')
        base = folder / 'scripts' / script
        source, sidecar, lock = (base.with_suffix(ext) for ext in ('.sh', '.script.yaml', '.script.lock'))
        expected.update(p.relative_to(root) for p in (source, sidecar, lock))
        require(document(sidecar).get('kind') == 'script', sidecar, 'expected script metadata')
        require(lock.is_file() and lock.stat().st_size == 0, lock, 'expected empty Bash lock')
        text = source.read_text(encoding='utf-8')
        require(not re.search(r'\b(send|submit|publish|post)\b', text, re.I), source, 'not draft-safe')
        lines = [line.strip() for line in text.splitlines() if line.strip() and not line.lstrip().startswith('#')]
        allowed = [f'exec uv run --project {PROJECT} james-launch {args} --json',
                   f'exec uv run james-launch {args} --json', f'exec bin/james-launch {args} --json']
        require(lines[:2] == ['set -euo pipefail', f'cd {PROJECT}'] and len(lines) == 3 and lines[-1] in allowed,
                source, 'expected only the assigned draft-safe command')
    for name, flow in SCHEDULES.items():
        item = folder / (name + '.schedule.yaml')
        expected.add(item.relative_to(root))
        data = document(item)
        cron = data.get('schedule')
        require(isinstance(cron, str) and len(cron.split()) == 6, item, 'expected six cron fields starting with seconds')
        require(data.get('enabled') is False, item, 'enabled must be false')
        require(data.get('is_flow') is True and data.get('script_path') == f'f/james_launch/{flow}',
                item, 'wrong flow target')
    require(actual == expected, tree, f'unexpected or missing asset(s): {sorted(actual ^ expected)}')
    return '3 flows, 2 disabled schedules, 3 script triples, 1 folder'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path, nargs='?', default=ROOT)
    try:
        print('windmill layout ok:', validate(parser.parse_args().root))
    except (ValueError, OSError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)

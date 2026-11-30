"""Skip markers for tests that need James's private data (packs/facts, packs/jobs).

The public toolkit repo (mrodgersjs-web/james-job-launch-toolkit) ships the tool only: the fact
base, the researched shortlist, the ledgers and the resume masters stay private. Those tests are
skipped, never deleted, so the same suite is still the build gate in the full checkout.
"""
from pathlib import Path

import pytest

from james_launch import resume

PACKS = Path(__file__).resolve().parents[3] / "packs"
RESEARCH = PACKS / "jobs" / "research"


def _rows() -> list[str]:
    out: list[str] = []
    for f in sorted(RESEARCH.glob("slice-*.jsonl")):
        out.extend(l for l in f.read_text().splitlines() if l.strip())
    return out


ROWS = _rows()

needs_facts = pytest.mark.skipif(
    not (resume.FACTS.is_file() and resume.FACTS.stat().st_size > 0),
    reason="private fact base packs/facts/james-facts.json is not in this checkout",
)
needs_master = pytest.mark.skipif(
    not (resume.MASTER.is_file() and resume.MASTER.stat().st_size > 0),
    reason="private resume master packs/templates is not in this checkout",
)
needs_research = pytest.mark.skipif(
    len(ROWS) < 40, reason="committed research rows (packs/jobs/research) are not in this checkout"
)

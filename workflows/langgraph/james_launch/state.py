"""Typed run state and run id minting."""
from __future__ import annotations

import operator
from datetime import datetime
from pathlib import Path
from typing import Annotated, Any, TypedDict


class JLState(TypedDict, total=False):
    run_id: str
    date: str
    paths: dict[str, str]
    facts: dict[str, Any]
    rubric: dict[str, Any]
    candidates: list[dict[str, Any]]
    scored: list[dict[str, Any]]
    selected: list[str]
    role_packs: dict[str, dict[str, Any]]
    kpis: dict[str, Any]
    holds: Annotated[list[str], operator.add]
    receipts: Annotated[list[str], operator.add]
    status_counts: dict[str, int]


STATE_KEYS = ("run_id", "date", "paths", "facts", "rubric", "candidates", "scored", "selected",
              "role_packs", "kpis", "holds", "receipts", "status_counts")


def mint_run_id(deliverables: Path, date: str | None = None, now: datetime | None = None) -> str:
    """Run id <date>-<hhmm>; a second run in the same minute appends -b (then -c...)."""
    now = now or datetime.now()
    d = date or now.strftime("%Y-%m-%d")
    base = f"{d}-{now.strftime('%H%M')}"
    if not (deliverables / base).exists():
        return base
    for suf in "bcdefghijklmnopqrstuvwxyz":
        cand = f"{base}-{suf}"
        if not (deliverables / cand).exists():
            return cand
    raise RuntimeError("run id space exhausted for this minute")

"""LangGraph StateGraph: discover -> knockouts -> score40 -> rank_select -> roles -> kpi -> pack -> followup."""
from __future__ import annotations

import json
from pathlib import Path

from langgraph.graph import END, START, StateGraph

from . import nodes, packs_in, packs_out
from .state import JLState

ORDER = ["discover", "knockouts", "score40", "rank_select", "roles", "kpi", "pack", "followup"]


def build_graph(stage: str = "all"):
    """stage 'all' runs every node in ORDER; a single named stage runs only that node."""
    order = ORDER if stage in (None, "", "all") else [stage]
    if any(n not in ORDER for n in order):
        raise ValueError(f"unknown stage {stage}; one of all,{','.join(ORDER)}")
    g = StateGraph(JLState)
    for n in order:
        g.add_node(n, getattr(nodes, n))
    g.add_edge(START, order[0])
    for a, b in zip(order, order[1:]):
        g.add_edge(a, b)
    g.add_edge(order[-1], END)
    return g.compile()


def default_paths(research: Path | None = None) -> dict:
    out = packs_out()
    return {"research": str(research or packs_in() / "jobs/research"), "jobs": str(out / "jobs"),
            "deliverables": str(out / "deliverables"), "ledger": str(out / "ledger")}


def run(run_id: str, date: str, paths: dict | None = None, stage: str = "all") -> dict:
    paths = paths or default_paths()
    init: JLState = {"run_id": run_id, "date": date, "paths": paths, "facts": {}, "rubric": {}, "candidates": [], "scored": [],
                     "selected": [], "role_packs": {}, "kpis": {}, "holds": [], "receipts": [], "status_counts": {}}
    return build_graph(stage).invoke(init)

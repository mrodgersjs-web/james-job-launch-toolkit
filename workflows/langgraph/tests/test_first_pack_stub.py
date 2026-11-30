"""First pack on the committed research row shapes: the stub pipeline produces a pack that validates."""
import json
from pathlib import Path

from james_launch import graph, validate

from data_gates import needs_research  # noqa: E402

FIX = Path(__file__).parent / "fixtures" / "role-sample.jsonl"
COMMITTED = Path(__file__).resolve().parents[3] / "packs/jobs/research"


@needs_research
def test_first_pack_stub_over_committed_rows(tmp_path, monkeypatch):
    r = tmp_path / "research"
    r.mkdir()
    rows = []
    for f in sorted(COMMITTED.glob("slice-*.jsonl")):
        rows.extend(l for l in f.read_text().splitlines() if l.strip())
    assert len(rows) >= 40
    (r / "slice-1.jsonl").write_text("\n".join(rows[:4]) + "\n")
    (r / "slice-1-overrides.jsonl").write_text(rows[[i for i, l in enumerate(rows) if "europcar" in l][0]] + "\n")
    monkeypatch.setenv("JL_ROOT", str(tmp_path / "root"))
    monkeypatch.setenv("JL_LLM_MODE", "stub")
    monkeypatch.setenv("JL_GATE_MODE", "offline")
    paths = graph.default_paths(r)
    st = graph.run("2026-11-30-0900", "2026-11-30", paths)
    base = Path(paths["deliverables"]) / "2026-11-30-0900"
    assert (base / "PACK.md").is_file()
    assert len([p for p in base.iterdir() if p.is_dir()]) >= 1
    ids = [p.name for p in base.iterdir() if p.is_dir()]
    assert any("europcar" in i for i in ids), ids  # the override row is discovered and packed
    v = validate.pack(Path(paths["deliverables"]), "2026-11-30-0900", Path(paths["ledger"]))
    assert v["ok"], v
    assert isinstance(st["holds"], list)

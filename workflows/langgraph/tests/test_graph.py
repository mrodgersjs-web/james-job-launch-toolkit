import json
from pathlib import Path

from james_launch import graph, nodes

FIX = Path(__file__).parent / "fixtures" / "role-sample.jsonl"


def test_graph_writes_folder_per_selected_role_and_pack(tmp_path, monkeypatch):
    r = tmp_path / "research"
    r.mkdir()
    (r / "slice-1.jsonl").write_text(FIX.read_text())
    real = nodes.role_pipeline

    def flaky(state, role, folder, people):
        if role["id"] == "acme-r1":
            raise RuntimeError("boom")
        return real(state, role, folder, people)
    monkeypatch.setattr(nodes, "role_pipeline", flaky)
    monkeypatch.setattr(nodes.scoring, "select", lambda s, rid, **k: {"run_id": rid, "selected": [x["id"] for x in s], "shortfall": 8, "tier_c_fill_flagged": []})
    paths = graph.default_paths(r)
    st = graph.run("2026-11-30-0900", "2026-11-30", paths)
    base = Path(paths["deliverables"]) / "2026-11-30-0900"
    assert len([p for p in base.iterdir() if p.is_dir()]) == 2
    assert (base / "PACK.md").is_file()
    assert any("acme-r1" in h for h in st["holds"])
    assert st["role_packs"]["venue-r2"]["status"] in ("PASS", "HOLD", "DEFERRED", "FAIL")

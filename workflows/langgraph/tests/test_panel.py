import json

import httpx

from james_launch import panel
from james_launch.llm import LLM


def test_advance_rate():
    s4 = [{"verdict": "ADVANCE" if i < 4 else "REJECT", "score_0_100": 97} for i in range(5)]
    s5 = [{"verdict": "ADVANCE", "score_0_100": 97} for _ in range(5)]
    assert panel.advance_rate_pct(s4) == 80 and panel.advance_rate_pct(s5) == 100
    assert not panel.passes(97, 80, [0.95, 0.95])
    assert panel.passes(97, 100, [0.95, 0.95])
    assert not panel.passes(97, 100, [0.95, 0.80])


class Fixed(LLM):
    def __init__(self, adv, score):
        super().__init__()
        self.adv, self.score, self.i = adv, score, 0

    def judge(self, prompt, kind="score"):
        self.i += 1
        return {"ok": True, "verdict": "ADVANCE" if (self.i - 1) % 5 < self.adv else "REJECT", "score_0_100": self.score}


def _mf(seat):
    def h(req):
        p = req.url.path
        table = [("/ontology/generate", {"project_id": "p"}), ("/graph/build", {"task_id": "t"}),
                 ("/graph/task/", {"status": "completed", "graph_id": "g"}), ("/entities/", {"entity_types": ["Person"]}),
                 ("/simulation/create", {"simulation_id": "s"}), ("/prepare/status", {"status": "completed"}),
                 ("/run-status", {"status": "completed"}), ("/profiles", {"profiles": [{"agent_id": i} for i in range(5)]}),
                 ("/interview", {"response": json.dumps(seat)})]
        for k, v in table:
            if k in p:
                return httpx.Response(200, json={"data": v})
        return httpx.Response(200, json={"data": {}})
    return httpx.MockTransport(h)


def test_mirofish_pass(monkeypatch):
    monkeypatch.delenv("JL_GATE_MODE")
    v = panel.verify("r", [("a", "t")], mode="mirofish", jev=lambda t: [0.95, 0.93],
                     transport=_mf({"verdict": "ADVANCE", "score_0_100": 98}), sleep=lambda s: None)
    assert v["status"] == "PASS" and v["final"]["advance_rate_pct"] == 100
    assert v["metric_type"] == "simulated_panel_composite" and v["disclaimer"] == panel.DISCLAIMER


def test_three_iterations_hold(monkeypatch):
    monkeypatch.delenv("JL_GATE_MODE")
    v = panel.verify("r", [("a", "1"), ("b", "2"), ("c", "3")], mode="mirofish", jev=lambda t: [0.95, 0.95],
                     transport=_mf({"verdict": "ADVANCE", "score_0_100": 80}), sleep=lambda s: None)
    assert v["status"] == "HOLD" and len(v["iterations"]) == 3


def test_unreachable_falls_back(monkeypatch):
    monkeypatch.delenv("JL_GATE_MODE")

    def boom(req):
        raise httpx.ConnectError("refused")
    v = panel.verify("r", [("a", "t")], transport=httpx.MockTransport(boom), llm=Fixed(5, 99), jev=lambda t: [0.99, 0.99])
    assert v["status"] == "DEFERRED_MIROFISH" and v["mode"] == "local_panel"


def test_offline_no_http():
    calls = []
    t = httpx.MockTransport(lambda r: calls.append(r) or httpx.Response(200))
    v = panel.verify("r", [("a", "t")], transport=t, llm=Fixed(4, 99))
    assert not calls and v["status"] == "DEFERRED_MIROFISH" and v["final"]["advance_rate_pct"] == 80


def test_verdict_written(tmp_path):
    d = json.loads(panel.write_verdict(panel.verify("r", [("a", "t")]), tmp_path).read_text())
    assert d["metric_type"] == "simulated_panel_composite" and d["disclaimer"] == panel.DISCLAIMER

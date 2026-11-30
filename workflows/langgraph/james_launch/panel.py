"""Five-seat hiring panel: MiroFish over HTTP, local_panel fallback. A simulated composite, never a hiring probability."""
from __future__ import annotations

import json
import os
import statistics
import time
from pathlib import Path
from typing import Any, Callable

import httpx

from .llm import LLM

DISCLAIMER = "Simulated hiring-panel composite; not a real-world hiring probability."
SEATS = ["ats_recruiter_ops", "executive_recruiter", "hiring_executive", "skeptical_coo", "candidate_advocate"]
MAX_ITER = 3


def advance_rate_pct(seats: list[dict]) -> float:
    return 100.0 * sum(1 for s in seats if s.get("verdict") == "ADVANCE") / 5


def composite(seats: list[dict]) -> float:
    return round(statistics.mean(float(s.get("score_0_100", 0)) for s in seats), 2) if seats else 0.0


def passes(comp: float, adv: float, jev: list[float | None]) -> bool:
    return comp >= 95 and adv >= 95 and len(jev) == 2 and all(j is not None and j >= 0.90 for j in jev)


class MiroFishError(Exception):
    pass


class MiroFish:
    def __init__(self, base: str, transport: httpx.BaseTransport | None = None, poll: float = 5.0, sleep: Callable = time.sleep):
        self.c = httpx.Client(base_url=base.rstrip("/"), transport=transport, timeout=120)
        self.poll, self.sleep = poll, sleep

    def _req(self, method: str, url: str, **kw) -> dict:
        for attempt in range(3):  # 2 retries on connection errors, none on 4xx
            try:
                r = self.c.request(method, url, **kw)
            except (httpx.ConnectError, httpx.TimeoutException, httpx.NetworkError) as e:
                if attempt == 2:
                    raise MiroFishError(str(e)) from e
                continue
            if r.status_code >= 400:
                raise MiroFishError(f"{url} {r.status_code}")
            j = r.json()
            return j.get("data", j) if isinstance(j, dict) else {}
        raise MiroFishError("unreachable")

    def _wait(self, fn: Callable[[], dict], limit: float) -> dict:
        waited = 0.0
        while True:
            d = fn()
            st = str(d.get("status", "")).lower()
            if st in ("completed", "ready", "done", "finished", "success"):
                return d
            if st in ("failed", "error"):
                raise MiroFishError(f"task failed: {d}")
            if waited >= limit:
                raise MiroFishError("poll timeout")
            self.sleep(self.poll); waited += self.poll

    def panel(self, seed: str, prompt: str) -> list[dict]:
        o = self._req("POST", "/api/graph/ontology/generate", data={"project_name": "james-panel", "simulation_requirement": prompt,
                      "additional_context": "fictional panel personas"}, files={"files": ("seed.md", seed.encode())})
        pid = o["project_id"]
        b = self._req("POST", "/api/graph/build", json={"project_id": pid, "graph_name": "james", "chunk_size": 700, "chunk_overlap": 70})
        t = self._wait(lambda: self._req("GET", f"/api/graph/task/{b['task_id']}"), 360)
        gid = t.get("graph_id") or b.get("graph_id")
        ents = self._req("GET", f"/api/simulation/entities/{gid}")
        types = ents.get("entity_types") or ["Person"]
        s = self._req("POST", "/api/simulation/create", json={"project_id": pid, "graph_id": gid, "enable_twitter": False, "enable_reddit": True})
        sid = s["simulation_id"]
        self._req("POST", "/api/simulation/prepare", json={"simulation_id": sid, "entity_types": types, "use_llm_for_profiles": True, "parallel_profile_count": 5})
        self._wait(lambda: self._req("POST", "/api/simulation/prepare/status", json={"simulation_id": sid}), 420)
        profs = self._req("GET", f"/api/simulation/{sid}/profiles", params={"platform": "reddit"})
        agents = [p.get("agent_id", i) for i, p in enumerate(profs.get("profiles", []))][:5] or list(range(5))
        self._req("POST", "/api/simulation/start", json={"simulation_id": sid, "platform": "reddit", "max_rounds": 4, "enable_graph_memory_update": True})
        self._wait(lambda: self._req("GET", f"/api/simulation/{sid}/run-status"), 360)
        seats = []
        for seat, aid in zip(SEATS, agents):
            r = self._req("POST", "/api/simulation/interview", json={"simulation_id": sid, "agent_id": aid, "prompt": f"[{seat}] {prompt}", "platform": "reddit", "timeout": 110})
            raw = r.get("response", r)
            seats.append({"seat": seat, **(json.loads(raw) if isinstance(raw, str) else raw)})
        self._req("POST", "/api/simulation/stop", json={"simulation_id": sid})
        return seats


def local_panel(text: str, llm: LLM) -> list[dict]:
    out = []
    for seat in SEATS:
        j = llm.judge(json.dumps({"seat": seat, "resume": text}), "panel")
        out.append({"seat": seat, "verdict": j.get("verdict", "REJECT"), "score_0_100": j.get("score_0_100", 0),
                    "top_strength": j.get("top_strength", ""), "top_blocker": j.get("top_blocker", j.get("blocked", "")),
                    "truthful_fix": j.get("truthful_fix", "")})
    return out


def verify(role_id: str, versions: list[tuple[str, str]], *, mode: str = "auto", jev: Callable[[str], list[float | None]] | None = None,
           llm: LLM | None = None, transport: httpx.BaseTransport | None = None, sleep: Callable = time.sleep,
           receipts: list[str] | None = None) -> dict:
    """versions: up to 3 (resume_sha12, clean_text). jev(text) -> [screen_median, recruiter_median]."""
    llm = llm or LLM()
    jev = jev or (lambda t: [None, None])
    offline = os.environ.get("JL_GATE_MODE") == "offline"
    eff = mode
    if mode in ("auto", "mirofish"):
        eff = "local_panel" if offline else "mirofish"
    iters, status, final = [], "HOLD", {"composite": None, "advance_rate_pct": None, "jev_median": None}
    fell_back = offline and mode in ("auto", "mirofish")
    for sha12, text in versions[:MAX_ITER]:
        if eff == "none":
            status = "DEFERRED"; break
        seats = None
        if eff == "mirofish":
            try:
                seats = MiroFish(os.environ.get("MIROFISH_URL", "http://127.0.0.1:5001"), transport, sleep=sleep).panel(text, f"Panel review for {role_id}")
            except MiroFishError:
                eff, fell_back = "local_panel", True
        if seats is None:
            seats = local_panel(text, llm)
        comp, adv, jm = composite(seats), advance_rate_pct(seats), jev(text)
        iters.append({"resume_sha12": sha12, "composite": comp, "advance_rate_pct": adv, "jev_median": jm, "seats": seats})
        final = {"composite": comp, "advance_rate_pct": adv, "jev_median": jm}
        if eff == "local_panel":
            status = "DEFERRED_MIROFISH"
            continue
        if passes(comp, adv, jm):
            status = "PASS"; break
        status = "HOLD"
    if fell_back or eff == "local_panel":
        status = "DEFERRED_MIROFISH" if status != "DEFERRED" else status
    return {"role_id": role_id, "metric_type": "simulated_panel_composite", "disclaimer": DISCLAIMER,
            "mode": eff, "iterations": iters, "final": final, "status": status,
            "missing_receipts": [], "receipts": receipts or []}


def write_verdict(v: dict, folder: Path) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    p = folder / "verdict.json"
    p.write_text(json.dumps(v, indent=2, sort_keys=True), encoding="utf-8")
    return p

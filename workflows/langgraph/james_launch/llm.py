"""OpenAI-compatible LLM client over httpx. Rejects Flash models. Stub mode is deterministic."""
from __future__ import annotations

import hashlib
import json
import os
from typing import Any

import httpx


class FlashModelError(ValueError):
    pass


def check_model(model: str | None) -> str:
    m = model or ""
    if "flash" in m.lower():
        raise FlashModelError(f"Flash models are not allowed: {m}")
    return m


def _stub(prompt: str, kind: str) -> dict[str, Any]:
    h = int(hashlib.sha256((kind + "|" + prompt).encode()).hexdigest()[:8], 16)
    if kind == "score":
        return {"ok": True, "score": 7 + h % 4, "evidence": "posting: stub judgment quoting the posting", "na": False}
    if kind == "panel":
        return {"ok": True, "verdict": "ADVANCE" if h % 5 else "REJECT", "score_0_100": 70 + h % 20,
                "top_strength": "multi-site P&L", "top_blocker": "industry transfer", "truthful_fix": "cite confirmed fleet facts"}
    return {"ok": True, "text": "stub"}


class LLM:
    def __init__(self, transport: httpx.BaseTransport | None = None):
        self.mode = os.environ.get("JL_LLM_MODE", "")
        self.model = check_model(os.environ.get("JL_LLM_MODEL", ""))
        self.base = os.environ.get("JL_LLM_BASE_URL", "").rstrip("/")
        self.key = os.environ.get("JL_LLM_API_KEY", "")
        self.transport = transport

    def judge(self, prompt: str, kind: str = "score") -> dict[str, Any]:
        """Return a JSON judgment. Errors become {'ok': False, 'blocked': 'BLOCKED:LLM'}; never raises (except Flash)."""
        check_model(self.model)
        if self.mode == "stub":
            return _stub(prompt, kind)
        if not self.base or not self.model:
            return {"ok": False, "blocked": "BLOCKED:LLM", "error": "JL_LLM_BASE_URL or JL_LLM_MODEL unset"}
        body = {"model": self.model, "temperature": 0, "response_format": {"type": "json_object"},
                "messages": [{"role": "system", "content": "Return only JSON."}, {"role": "user", "content": prompt}]}
        try:
            with httpx.Client(transport=self.transport, timeout=60) as c:
                r = c.post(f"{self.base}/chat/completions", json=body, headers={"Authorization": f"Bearer {self.key}"})
                r.raise_for_status()
                content = r.json()["choices"][0]["message"]["content"]
                out = json.loads(content)
                out.setdefault("ok", True)
                return out
        except Exception as e:  # noqa: BLE001
            return {"ok": False, "blocked": "BLOCKED:LLM", "error": str(e)[:200]}

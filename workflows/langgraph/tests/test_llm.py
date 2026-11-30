import httpx
import pytest

from james_launch.llm import LLM, FlashModelError


def test_flash_rejected_before_http(monkeypatch):
    calls = []
    monkeypatch.setenv("JL_LLM_MODE", "")
    monkeypatch.setenv("JL_LLM_MODEL", "Gemini-Flash-2")
    with pytest.raises(FlashModelError):
        LLM(transport=httpx.MockTransport(lambda r: calls.append(r) or httpx.Response(200))).judge("x")
    assert not calls


def test_endpoint_error_blocked(monkeypatch):
    monkeypatch.setenv("JL_LLM_MODE", "")
    monkeypatch.setenv("JL_LLM_BASE_URL", "http://llm.test/v1")
    r = LLM(transport=httpx.MockTransport(lambda req: httpx.Response(500))).judge("x")
    assert r["ok"] is False and r["blocked"] == "BLOCKED:LLM"


def test_endpoint_ok(monkeypatch):
    monkeypatch.setenv("JL_LLM_MODE", "")
    monkeypatch.setenv("JL_LLM_BASE_URL", "http://llm.test/v1")
    body = {"choices": [{"message": {"content": '{"score": 7, "evidence": "e"}'}}]}
    assert LLM(transport=httpx.MockTransport(lambda req: httpx.Response(200, json=body))).judge("x")["score"] == 7


def test_stub_deterministic():
    assert LLM().judge("same") == LLM().judge("same")

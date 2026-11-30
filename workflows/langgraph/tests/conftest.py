import pytest


@pytest.fixture(autouse=True)
def _env(tmp_path, monkeypatch):
    monkeypatch.setenv("JL_LLM_MODE", "stub")
    monkeypatch.setenv("JL_GATE_MODE", "offline")
    monkeypatch.setenv("JL_ROOT", str(tmp_path / "root"))
    monkeypatch.setenv("JL_LLM_MODEL", "stub-model")
    monkeypatch.delenv("JL_GATE_HOST", raising=False)
    yield

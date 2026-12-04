from unittest.mock import AsyncMock

import pytest
from fastapi.testclient import TestClient

from app import main as main_module
from app.main import app


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def test_health_ok(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(main_module.ollama_client, "is_reachable", AsyncMock(return_value=True))
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok", "ollama_reachable": True}


def test_health_degraded(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(main_module.ollama_client, "is_reachable", AsyncMock(return_value=False))
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "degraded", "ollama_reachable": False}


def test_list_models(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        main_module.ollama_client,
        "list_models",
        AsyncMock(return_value=[{"name": "gemma:2b", "size": 123, "modified_at": "2026-01-01"}]),
    )
    resp = client.get("/api/models")
    assert resp.status_code == 200
    assert resp.json() == [{"name": "gemma:2b", "size": 123, "modified_at": "2026-01-01"}]


def test_generate(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        main_module.ollama_client,
        "generate",
        AsyncMock(
            return_value={
                "response": "Olá, mundo!",
                "eval_count": 20,
                "eval_duration": 2_000_000_000,
            }
        ),
    )
    resp = client.post("/api/generate", json={"prompt": "Diga olá"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["response"] == "Olá, mundo!"
    assert body["tokens_per_second"] == 10.0
    assert body["eval_duration_ms"] == 2000.0


def test_chat(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        main_module.ollama_client,
        "chat",
        AsyncMock(
            return_value={
                "message": {"role": "assistant", "content": "Oi!"},
                "eval_count": 5,
                "eval_duration": 1_000_000_000,
            }
        ),
    )
    resp = client.post("/api/chat", json={"messages": [{"role": "user", "content": "oi"}]})
    assert resp.status_code == 200
    body = resp.json()
    assert body["message"]["content"] == "Oi!"
    assert body["tokens_per_second"] == 5.0


def test_metrics(client: TestClient) -> None:
    resp = client.get("/api/metrics")
    assert resp.status_code == 200
    body = resp.json()
    assert "cpu_percent" in body
    assert "memory_used_mb" in body
    assert "memory_total_mb" in body

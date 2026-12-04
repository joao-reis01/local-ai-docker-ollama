import time
from typing import Any

import httpx

from .config import settings


class OllamaError(RuntimeError):
    """Erro ao comunicar com o Ollama."""


class OllamaClient:
    """Cliente fino sobre a API HTTP do Ollama (https://github.com/ollama/ollama)."""

    def __init__(self, base_url: str, timeout: float) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout

    async def list_models(self) -> list[dict[str, Any]]:
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            resp = await client.get(f"{self._base_url}/api/tags")
        self._raise_for_status(resp)
        return resp.json().get("models", [])

    async def generate(
        self, model: str, prompt: str, temperature: float | None
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {"model": model, "prompt": prompt, "stream": False}
        if temperature is not None:
            payload["options"] = {"temperature": temperature}

        start = time.perf_counter()
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            resp = await client.post(f"{self._base_url}/api/generate", json=payload)
        elapsed = time.perf_counter() - start

        self._raise_for_status(resp)
        data = resp.json()
        data["_wall_time_s"] = elapsed
        return data

    async def chat(self, model: str, messages: list[dict[str, str]]) -> dict[str, Any]:
        payload = {"model": model, "messages": messages, "stream": False}

        start = time.perf_counter()
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            resp = await client.post(f"{self._base_url}/api/chat", json=payload)
        elapsed = time.perf_counter() - start

        self._raise_for_status(resp)
        data = resp.json()
        data["_wall_time_s"] = elapsed
        return data

    async def is_reachable(self) -> bool:
        try:
            async with httpx.AsyncClient(timeout=3.0) as client:
                resp = await client.get(f"{self._base_url}/api/tags")
            return resp.status_code == 200
        except httpx.HTTPError:
            return False

    @staticmethod
    def _raise_for_status(resp: httpx.Response) -> None:
        if resp.status_code >= 400:
            raise OllamaError(f"Ollama respondeu {resp.status_code}: {resp.text}")


ollama_client = OllamaClient(settings.ollama_base_url, settings.request_timeout)

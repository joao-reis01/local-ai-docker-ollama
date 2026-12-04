from typing import Any

import psutil
from fastapi import FastAPI, HTTPException

from .config import settings
from .models import (
    ChatMessage,
    ChatRequest,
    ChatResponse,
    GenerateRequest,
    GenerateResponse,
    HealthStatus,
    ModelInfo,
    ResourceMetrics,
)
from .ollama_client import OllamaError, ollama_client

app = FastAPI(
    title="Local AI API",
    description=(
        "API REST que orquestra modelos de linguagem locais (LLMs) executados "
        "via Ollama em containers Docker, expondo geração de texto, chat e "
        "métricas de inferência/consumo de recursos."
    ),
    version="1.0.0",
)


def _tokens_per_second(eval_count: int | None, eval_duration_ns: int | None) -> float | None:
    if not eval_count or not eval_duration_ns:
        return None
    seconds = eval_duration_ns / 1e9
    if seconds <= 0:
        return None
    return round(eval_count / seconds, 2)


@app.get("/health", response_model=HealthStatus)
async def health() -> HealthStatus:
    ollama_ok = await ollama_client.is_reachable()
    return HealthStatus(status="ok" if ollama_ok else "degraded", ollama_reachable=ollama_ok)


@app.get("/api/models", response_model=list[ModelInfo])
async def list_models() -> list[ModelInfo]:
    try:
        raw = await ollama_client.list_models()
    except OllamaError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    return [
        ModelInfo(name=m.get("name", ""), size=m.get("size"), modified_at=m.get("modified_at"))
        for m in raw
    ]


@app.post("/api/generate", response_model=GenerateResponse)
async def generate(req: GenerateRequest) -> GenerateResponse:
    model = req.model or settings.default_model
    try:
        data: dict[str, Any] = await ollama_client.generate(model, req.prompt, req.temperature)
    except OllamaError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    eval_count = data.get("eval_count")
    eval_duration = data.get("eval_duration")
    return GenerateResponse(
        model=model,
        response=data.get("response", ""),
        eval_count=eval_count,
        eval_duration_ms=(eval_duration / 1e6) if eval_duration else None,
        tokens_per_second=_tokens_per_second(eval_count, eval_duration),
    )


@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest) -> ChatResponse:
    model = req.model or settings.default_model
    messages = [m.model_dump() for m in req.messages]
    try:
        data: dict[str, Any] = await ollama_client.chat(model, messages)
    except OllamaError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    eval_count = data.get("eval_count")
    eval_duration = data.get("eval_duration")
    message = data.get("message", {"role": "assistant", "content": ""})
    return ChatResponse(
        model=model,
        message=ChatMessage(
            role=message.get("role", "assistant"), content=message.get("content", "")
        ),
        eval_count=eval_count,
        eval_duration_ms=(eval_duration / 1e6) if eval_duration else None,
        tokens_per_second=_tokens_per_second(eval_count, eval_duration),
    )


@app.get("/api/metrics", response_model=ResourceMetrics)
async def metrics() -> ResourceMetrics:
    vm = psutil.virtual_memory()
    return ResourceMetrics(
        cpu_percent=psutil.cpu_percent(interval=0.2),
        memory_used_mb=round((vm.total - vm.available) / (1024 * 1024), 1),
        memory_total_mb=round(vm.total / (1024 * 1024), 1),
        memory_percent=vm.percent,
    )

from typing import Literal, Optional

from pydantic import BaseModel, Field


class GenerateRequest(BaseModel):
    prompt: str
    model: Optional[str] = None
    temperature: Optional[float] = Field(default=None, ge=0, le=2)


class GenerateResponse(BaseModel):
    model: str
    response: str
    eval_count: Optional[int] = None
    eval_duration_ms: Optional[float] = None
    tokens_per_second: Optional[float] = None


class ChatMessage(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessage]
    model: Optional[str] = None


class ChatResponse(BaseModel):
    model: str
    message: ChatMessage
    eval_count: Optional[int] = None
    eval_duration_ms: Optional[float] = None
    tokens_per_second: Optional[float] = None


class ModelInfo(BaseModel):
    name: str
    size: Optional[int] = None
    modified_at: Optional[str] = None


class ResourceMetrics(BaseModel):
    cpu_percent: float
    memory_used_mb: float
    memory_total_mb: float
    memory_percent: float


class HealthStatus(BaseModel):
    status: Literal["ok", "degraded"]
    ollama_reachable: bool

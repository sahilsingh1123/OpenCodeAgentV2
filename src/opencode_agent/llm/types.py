from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any, Literal, Protocol

from pydantic import BaseModel, Field


Role = Literal["system", "user", "assistant", "tool"]


class ToolCall(BaseModel):
    id: str
    name: str
    arguments: dict[str, Any] = Field(default_factory=dict)


class ToolResponse(BaseModel):
    tool_call_id: str
    name: str
    content: str
    is_error: bool = False
    metadata: dict[str, Any] = Field(default_factory=dict)


class Message(BaseModel):
    role: Role
    content: str
    tool_calls: list[ToolCall] = Field(default_factory=list)
    tool_call_id: str | None = None


class ToolSpec(BaseModel):
    name: str
    description: str
    parameters: dict[str, Any] = Field(default_factory=dict)


class GenerateRequest(BaseModel):
    messages: list[Message]
    model: str | None = None
    tools: list[ToolSpec] = Field(default_factory=list)
    temperature: float = 0.2
    timeout_seconds: float = 120.0
    response_format: dict[str, Any] | None = None


class GenerateChunk(BaseModel):
    content: str = ""
    done: bool = False
    tool_calls: list[ToolCall] = Field(default_factory=list)


class GenerateResponse(BaseModel):
    message: Message
    raw: dict[str, Any] = Field(default_factory=dict)


class LLMProvider(Protocol):
    async def generate(self, request: GenerateRequest) -> GenerateResponse:
        ...

    async def stream(self, request: GenerateRequest) -> AsyncIterator[GenerateChunk]:
        ...


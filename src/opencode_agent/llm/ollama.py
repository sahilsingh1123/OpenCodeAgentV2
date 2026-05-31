from __future__ import annotations

import json
from collections.abc import AsyncIterator
from typing import Any

import httpx

from opencode_agent.llm.retry import RetryPolicy
from opencode_agent.llm.types import (
    GenerateChunk,
    GenerateRequest,
    GenerateResponse,
    Message,
    ToolCall,
)


class OllamaProvider:
    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        default_model: str = "qwen3-coder",
        retry_policy: RetryPolicy | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.default_model = default_model
        self.retry_policy = retry_policy or RetryPolicy()

    async def generate(self, request: GenerateRequest) -> GenerateResponse:
        async def call() -> GenerateResponse:
            async with httpx.AsyncClient(timeout=request.timeout_seconds) as client:
                response = await client.post(
                    f"{self.base_url}/api/chat",
                    json=self._payload(request, stream=False),
                )
                response.raise_for_status()
                data = response.json()
            message_data = data.get("message", {})
            return GenerateResponse(
                message=Message(
                    role="assistant",
                    content=message_data.get("content", ""),
                    tool_calls=self._parse_tool_calls(message_data.get("tool_calls", [])),
                ),
                raw=data,
            )

        return await self.retry_policy.run(call)

    async def stream(self, request: GenerateRequest) -> AsyncIterator[GenerateChunk]:
        async with httpx.AsyncClient(timeout=request.timeout_seconds) as client:
            async with client.stream(
                "POST",
                f"{self.base_url}/api/chat",
                json=self._payload(request, stream=True),
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line:
                        continue
                    data = json.loads(line)
                    message = data.get("message", {})
                    yield GenerateChunk(
                        content=message.get("content", ""),
                        done=bool(data.get("done", False)),
                        tool_calls=self._parse_tool_calls(message.get("tool_calls", [])),
                    )

    def _payload(self, request: GenerateRequest, stream: bool) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "model": request.model or self.default_model,
            "messages": [m.model_dump(exclude_none=True) for m in request.messages],
            "stream": stream,
            "options": {"temperature": request.temperature},
        }
        if request.tools:
            payload["tools"] = [
                {
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description,
                        "parameters": tool.parameters,
                    },
                }
                for tool in request.tools
            ]
        if request.response_format:
            payload["format"] = request.response_format
        return payload

    def _parse_tool_calls(self, values: list[dict[str, Any]]) -> list[ToolCall]:
        calls: list[ToolCall] = []
        for index, value in enumerate(values):
            function = value.get("function", value)
            calls.append(
                ToolCall(
                    id=str(value.get("id", f"tool-{index}")),
                    name=function.get("name", ""),
                    arguments=function.get("arguments", {}) or {},
                )
            )
        return calls


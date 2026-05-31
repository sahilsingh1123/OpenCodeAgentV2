from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel, Field


class ToolResult(BaseModel):
    ok: bool
    content: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class ToolContext(BaseModel):
    workspace_root: str
    session_id: str | None = None
    permission_mode: str = "ask"


class Tool(ABC):
    name: str
    description: str
    parameters: dict[str, Any] = {"type": "object", "properties": {}}

    @abstractmethod
    async def execute(self, arguments: dict[str, Any], context: ToolContext) -> ToolResult:
        ...


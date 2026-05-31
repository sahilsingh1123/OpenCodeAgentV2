from __future__ import annotations

from dataclasses import dataclass

from opencode_agent.tools.base import Tool


@dataclass(frozen=True)
class MCPServer:
    name: str
    tools: list[Tool]


class MCPLayer:
    def __init__(self) -> None:
        self._servers: dict[str, MCPServer] = {}

    def register_server(self, server: MCPServer) -> None:
        self._servers[server.name] = server

    def list_tools(self) -> list[Tool]:
        return [tool for server in self._servers.values() for tool in server.tools]


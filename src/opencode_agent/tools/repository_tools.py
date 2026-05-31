from __future__ import annotations

import json

from opencode_agent.repository import RepositoryIndexer
from opencode_agent.tools.base import Tool, ToolContext, ToolResult
from opencode_agent.workspace import Workspace


class SummarizeFileTool(Tool):
    name = "summarize_file"
    description = "Summarize functions, classes, and imports in one file."
    parameters = {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}

    async def execute(self, arguments: dict, context: ToolContext) -> ToolResult:
        summary = RepositoryIndexer(Workspace(context.workspace_root)).summarize_file(arguments["path"])
        return ToolResult(ok=True, content=json.dumps(summary.to_dict(), indent=2))


class SummarizeDirectoryTool(Tool):
    name = "summarize_directory"
    description = "Summarize supported source files in the repository."

    async def execute(self, arguments: dict, context: ToolContext) -> ToolResult:
        summaries = RepositoryIndexer(Workspace(context.workspace_root)).index()
        return ToolResult(ok=True, content=json.dumps([item.to_dict() for item in summaries], indent=2))


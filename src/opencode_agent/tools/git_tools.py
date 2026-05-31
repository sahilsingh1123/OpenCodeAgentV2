from __future__ import annotations

from opencode_agent.tools.base import Tool, ToolContext, ToolResult
from opencode_agent.tools.command_tools import ExecuteCommandTool


class GitCommandTool(Tool):
    command: str = ""

    async def execute(self, arguments: dict, context: ToolContext) -> ToolResult:
        return await ExecuteCommandTool().execute(
            {"command": self.command.format(**arguments), "approved": arguments.get("approved", False)},
            context,
        )


class GitStatusTool(GitCommandTool):
    name = "git_status"
    description = "Show git status."
    command = "git status --short"


class GitDiffTool(GitCommandTool):
    name = "git_diff"
    description = "Show git diff."
    command = "git diff"


class GitLogTool(GitCommandTool):
    name = "git_log"
    description = "Show recent git log."
    command = "git log --oneline -n {limit}"
    parameters = {"type": "object", "properties": {"limit": {"type": "integer", "default": 10}}}

    async def execute(self, arguments: dict, context: ToolContext) -> ToolResult:
        arguments = {"limit": 10, **arguments}
        return await super().execute(arguments, context)


class GitCommitTool(GitCommandTool):
    name = "git_commit"
    description = "Create a git commit with a provided message."
    command = "git commit -m {message}"
    parameters = {
        "type": "object",
        "properties": {"message": {"type": "string"}, "approved": {"type": "boolean", "default": False}},
        "required": ["message"],
    }


from __future__ import annotations

from opencode_agent.tools.base import Tool, ToolContext, ToolResult
from opencode_agent.tools.command_tools import ExecuteCommandTool


class RunPytestTool(Tool):
    name = "run_pytest"
    description = "Run pytest for the workspace or a target path."
    parameters = {"type": "object", "properties": {"target": {"type": "string", "default": "tests"}}}

    async def execute(self, arguments: dict, context: ToolContext) -> ToolResult:
        target = arguments.get("target", "tests")
        return await ExecuteCommandTool().execute(
            {"command": f"python3 -m pytest {target}", "approved": True, "timeout": 300},
            context,
        )


class RunSingleTestTool(RunPytestTool):
    name = "run_single_test"
    description = "Run one pytest test node."


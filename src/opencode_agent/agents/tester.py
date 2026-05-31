from __future__ import annotations

from dataclasses import dataclass

from opencode_agent.tools.base import ToolContext
from opencode_agent.tools.command_tools import ExecuteCommandTool


@dataclass(frozen=True)
class TestRun:
    ok: bool
    output: str


class TesterAgent:
    async def run_pytest(self, context: ToolContext, target: str = "tests") -> TestRun:
        tool = ExecuteCommandTool()
        result = await tool.execute(
            {"command": f"python3 -m pytest {target}", "approved": True, "timeout": 300},
            context,
        )
        return TestRun(ok=result.ok, output=result.content)


from __future__ import annotations

import asyncio

from opencode_agent.permissions import PermissionPolicy
from opencode_agent.security import CommandSecurity
from opencode_agent.tools.base import Tool, ToolContext, ToolResult
from opencode_agent.workspace import Workspace


class ExecuteCommandTool(Tool):
    name = "execute_command"
    description = "Execute a shell command in the workspace with security assessment."
    parameters = {
        "type": "object",
        "properties": {
            "command": {"type": "string"},
            "approved": {"type": "boolean", "default": False},
            "timeout": {"type": "number", "default": 120},
        },
        "required": ["command"],
    }

    async def execute(self, arguments: dict, context: ToolContext) -> ToolResult:
        workspace = Workspace(context.workspace_root)
        assessment = CommandSecurity().assess(arguments["command"])
        PermissionPolicy(context.permission_mode).ensure_command(
            assessment,
            approved=bool(arguments.get("approved", False)),
        )
        proc = await asyncio.create_subprocess_shell(
            arguments["command"],
            cwd=str(workspace.root),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        try:
            stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=float(arguments.get("timeout", 120)))
        except TimeoutError:
            proc.kill()
            return ToolResult(ok=False, content="Command timed out", metadata={"risk": assessment.risk})
        output = stdout.decode(errors="replace") + stderr.decode(errors="replace")
        return ToolResult(
            ok=proc.returncode == 0,
            content=output,
            metadata={"returncode": proc.returncode, "risk": assessment.risk, "reason": assessment.reason},
        )


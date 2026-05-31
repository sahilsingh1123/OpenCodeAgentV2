from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel

from opencode_agent.runtime import AgentRuntime
from opencode_agent.tools.base import ToolContext


class TaskRequest(BaseModel):
    task: str


def create_app(workspace_root: str | Path = "."):
    try:
        from fastapi import FastAPI
    except ImportError as exc:
        raise RuntimeError("Install opencode-agent[server] to use the FastAPI server") from exc

    runtime = AgentRuntime(workspace_root)
    app = FastAPI(title="OpenCodeAgent")

    @app.get("/tools")
    async def tools():
        return [tool.name for tool in runtime.tools.list()]

    @app.get("/workspace")
    async def workspace():
        return {"root": str(runtime.workspace.root)}

    @app.post("/plan")
    async def plan(request: TaskRequest):
        return [step.__dict__ for step in runtime.planner.plan(request.task)]

    @app.post("/execute")
    async def execute(request: TaskRequest):
        result = await runtime.executor.run(
            request.task,
            ToolContext(workspace_root=str(runtime.workspace.root), permission_mode="ask"),
        )
        return {
            "session_id": result.session_id,
            "messages": [message.model_dump() for message in result.messages],
            "observations": result.observations,
        }

    @app.post("/workspace/index")
    async def index():
        return {"indexed_files": runtime.index_repository()}

    @app.get("/memory")
    async def memory():
        return [memory.__dict__ for memory in runtime.memory.list()]

    @app.get("/sessions/{session_id}")
    async def sessions(session_id: str):
        return [event.__dict__ for event in runtime.sessions.list_events(session_id)]

    return app


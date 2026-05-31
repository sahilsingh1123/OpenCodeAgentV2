from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path

from opencode_agent.runtime import AgentRuntime
from opencode_agent.tools.base import ToolContext


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="opencode")
    parser.add_argument("--workspace", default=".")
    sub = parser.add_subparsers(dest="command", required=True)

    plan = sub.add_parser("plan")
    plan.add_argument("task")

    run = sub.add_parser("run")
    run.add_argument("task")
    run.add_argument("--permission-mode", default="ask", choices=["read_only", "ask", "auto", "full_auto"])

    sub.add_parser("index")

    memory = sub.add_parser("memory")
    memory.add_argument("--scope")

    sub.add_parser("tools")
    sub.add_parser("chat")
    return parser


async def async_main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    runtime = AgentRuntime(Path(args.workspace))

    if args.command == "plan":
        print(json.dumps([step.__dict__ for step in runtime.planner.plan(args.task)], indent=2))
        return 0
    if args.command == "index":
        print(json.dumps({"indexed_files": runtime.index_repository()}, indent=2))
        return 0
    if args.command == "memory":
        print(json.dumps([memory.__dict__ for memory in runtime.memory.list(args.scope)], indent=2))
        return 0
    if args.command == "tools":
        print("\n".join(tool.name for tool in runtime.tools.list()))
        return 0
    if args.command == "run":
        result = await runtime.executor.run(
            args.task,
            ToolContext(workspace_root=str(runtime.workspace.root), permission_mode=args.permission_mode),
        )
        print(json.dumps({"session_id": result.session_id, "observations": result.observations}, indent=2))
        return 0
    if args.command == "chat":
        print("Interactive chat is intentionally thin in this scaffold; use `opencode run` for agent execution.")
        return 0
    return 1


def main(argv: list[str] | None = None) -> int:
    return asyncio.run(async_main(argv))


if __name__ == "__main__":
    raise SystemExit(main())


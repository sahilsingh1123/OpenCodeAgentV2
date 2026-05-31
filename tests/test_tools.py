import asyncio
from pathlib import Path

from opencode_agent.tools.base import ToolContext
from opencode_agent.tools.file_tools import ReadFileTool, WriteFileTool
from opencode_agent.tools.search_tools import GrepTool


def test_file_tools_round_trip(tmp_path: Path) -> None:
    async def run() -> None:
        context = ToolContext(workspace_root=str(tmp_path), permission_mode="auto")

        write = await WriteFileTool().execute({"path": "hello.txt", "content": "hello world"}, context)
        read = await ReadFileTool().execute({"path": "hello.txt"}, context)

        assert write.ok
        assert read.content == "hello world"

    asyncio.run(run())


def test_grep_finds_match(tmp_path: Path) -> None:
    async def run() -> None:
        (tmp_path / "hello.py").write_text("def hello():\n    pass\n")
        context = ToolContext(workspace_root=str(tmp_path), permission_mode="auto")

        result = await GrepTool().execute({"pattern": "hello"}, context)

        assert "hello.py:1:def hello():" in result.content

    asyncio.run(run())

from __future__ import annotations

from opencode_agent.tools.command_tools import ExecuteCommandTool
from opencode_agent.tools.file_tools import (
    CreateFileTool,
    DeleteFileTool,
    EditFileTool,
    ListDirectoryTool,
    ReadFileTool,
    WriteFileTool,
)
from opencode_agent.tools.git_tools import GitCommitTool, GitDiffTool, GitLogTool, GitStatusTool
from opencode_agent.tools.registry import ToolRegistry
from opencode_agent.tools.repository_tools import SummarizeDirectoryTool, SummarizeFileTool
from opencode_agent.tools.search_tools import GrepTool, SearchFilesTool, SearchSymbolsTool
from opencode_agent.tools.testing_tools import RunPytestTool, RunSingleTestTool


def default_tool_registry() -> ToolRegistry:
    return ToolRegistry(
        [
            ReadFileTool(),
            WriteFileTool(),
            EditFileTool(),
            CreateFileTool(),
            DeleteFileTool(),
            ListDirectoryTool(),
            GrepTool(),
            SearchFilesTool(),
            SearchSymbolsTool(),
            ExecuteCommandTool(),
            GitStatusTool(),
            GitDiffTool(),
            GitCommitTool(),
            GitLogTool(),
            RunPytestTool(),
            RunSingleTestTool(),
            SummarizeFileTool(),
            SummarizeDirectoryTool(),
        ]
    )


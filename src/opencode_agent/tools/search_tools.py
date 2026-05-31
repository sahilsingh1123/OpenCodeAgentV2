from __future__ import annotations

import fnmatch
import re

from opencode_agent.tools.base import Tool, ToolContext, ToolResult
from opencode_agent.workspace import Workspace


class GrepTool(Tool):
    name = "grep"
    description = "Search text files in the workspace using a regular expression."
    parameters = {
        "type": "object",
        "properties": {"pattern": {"type": "string"}, "glob": {"type": "string", "default": "*"}},
        "required": ["pattern"],
    }

    async def execute(self, arguments: dict, context: ToolContext) -> ToolResult:
        workspace = Workspace(context.workspace_root)
        root = workspace.root
        regex = re.compile(arguments["pattern"])
        glob = arguments.get("glob", "*")
        matches: list[str] = []
        for path in root.rglob("*"):
            if not path.is_file() or not fnmatch.fnmatch(path.name, glob):
                continue
            try:
                for lineno, line in enumerate(path.read_text(errors="ignore").splitlines(), start=1):
                    if regex.search(line):
                        matches.append(f"{path.relative_to(root)}:{lineno}:{line}")
            except OSError:
                continue
        return ToolResult(ok=True, content="\n".join(matches), metadata={"count": len(matches)})


class SearchFilesTool(Tool):
    name = "search_files"
    description = "Find files by glob inside the workspace."
    parameters = {
        "type": "object",
        "properties": {"glob": {"type": "string"}},
        "required": ["glob"],
    }

    async def execute(self, arguments: dict, context: ToolContext) -> ToolResult:
        root = Workspace(context.workspace_root).root
        matches = sorted(str(path.relative_to(root)) for path in root.rglob(arguments["glob"]) if path.is_file())
        return ToolResult(ok=True, content="\n".join(matches), metadata={"count": len(matches)})


class SearchSymbolsTool(GrepTool):
    name = "search_symbols"
    description = "Find likely class/function symbols by name."

    async def execute(self, arguments: dict, context: ToolContext) -> ToolResult:
        name = re.escape(arguments["name"] if "name" in arguments else arguments.get("pattern", ""))
        return await super().execute({"pattern": rf"(def|class|function|const|let|var)\s+{name}"}, context)


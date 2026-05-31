from __future__ import annotations

from pathlib import Path

from opencode_agent.permissions import PermissionPolicy
from opencode_agent.tools.base import Tool, ToolContext, ToolResult
from opencode_agent.workspace import Workspace


class ReadFileTool(Tool):
    name = "read_file"
    description = "Read a UTF-8 text file inside the workspace."
    parameters = {
        "type": "object",
        "properties": {"path": {"type": "string"}},
        "required": ["path"],
    }

    async def execute(self, arguments: dict, context: ToolContext) -> ToolResult:
        path = Workspace(context.workspace_root).safe_path(arguments["path"])
        return ToolResult(ok=True, content=path.read_text(), metadata={"path": str(path)})


class WriteFileTool(Tool):
    name = "write_file"
    description = "Write UTF-8 text to a file inside the workspace."
    parameters = {
        "type": "object",
        "properties": {"path": {"type": "string"}, "content": {"type": "string"}},
        "required": ["path", "content"],
    }

    async def execute(self, arguments: dict, context: ToolContext) -> ToolResult:
        PermissionPolicy(context.permission_mode).ensure_file_write()
        path = Workspace(context.workspace_root).safe_path(arguments["path"])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(arguments["content"])
        return ToolResult(ok=True, content=f"Wrote {path}", metadata={"path": str(path)})


class CreateFileTool(WriteFileTool):
    name = "create_file"
    description = "Create a new UTF-8 text file inside the workspace."

    async def execute(self, arguments: dict, context: ToolContext) -> ToolResult:
        path = Workspace(context.workspace_root).safe_path(arguments["path"])
        if path.exists():
            return ToolResult(ok=False, content=f"File already exists: {path}")
        return await super().execute(arguments, context)


class EditFileTool(Tool):
    name = "edit_file"
    description = "Replace one exact text snippet with another inside a workspace file."
    parameters = {
        "type": "object",
        "properties": {
            "path": {"type": "string"},
            "old": {"type": "string"},
            "new": {"type": "string"},
        },
        "required": ["path", "old", "new"],
    }

    async def execute(self, arguments: dict, context: ToolContext) -> ToolResult:
        PermissionPolicy(context.permission_mode).ensure_file_write()
        path = Workspace(context.workspace_root).safe_path(arguments["path"])
        text = path.read_text()
        if arguments["old"] not in text:
            return ToolResult(ok=False, content="Old text not found")
        path.write_text(text.replace(arguments["old"], arguments["new"], 1))
        return ToolResult(ok=True, content=f"Edited {path}", metadata={"path": str(path)})


class DeleteFileTool(Tool):
    name = "delete_file"
    description = "Delete a file inside the workspace."
    parameters = {
        "type": "object",
        "properties": {"path": {"type": "string"}},
        "required": ["path"],
    }

    async def execute(self, arguments: dict, context: ToolContext) -> ToolResult:
        PermissionPolicy(context.permission_mode).ensure_file_write()
        path = Workspace(context.workspace_root).safe_path(arguments["path"])
        if path.is_dir():
            return ToolResult(ok=False, content="Refusing to delete directory with delete_file")
        path.unlink(missing_ok=True)
        return ToolResult(ok=True, content=f"Deleted {path}", metadata={"path": str(path)})


class ListDirectoryTool(Tool):
    name = "list_directory"
    description = "List files and directories inside a workspace directory."
    parameters = {
        "type": "object",
        "properties": {"path": {"type": "string", "default": "."}},
    }

    async def execute(self, arguments: dict, context: ToolContext) -> ToolResult:
        path = Workspace(context.workspace_root).safe_path(arguments.get("path", "."))
        entries = sorted(Path(path).iterdir(), key=lambda p: (p.is_file(), p.name.lower()))
        return ToolResult(
            ok=True,
            content="\n".join(entry.name + ("/" if entry.is_dir() else "") for entry in entries),
            metadata={"path": str(path)},
        )


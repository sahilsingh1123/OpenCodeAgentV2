from __future__ import annotations

import ast
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path

from opencode_agent.workspace import Workspace


@dataclass(frozen=True)
class Symbol:
    name: str
    kind: str
    line: int


@dataclass(frozen=True)
class FileSummary:
    file: str
    summary: str
    imports: list[str] = field(default_factory=list)
    functions: list[Symbol] = field(default_factory=list)
    classes: list[Symbol] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


class RepositoryIndexer:
    supported = {".py", ".js", ".jsx", ".ts", ".tsx"}

    def __init__(self, workspace: Workspace) -> None:
        self.workspace = workspace

    def index(self) -> list[FileSummary]:
        summaries: list[FileSummary] = []
        for path in self.workspace.root.rglob("*"):
            if path.is_file() and path.suffix in self.supported and ".git" not in path.parts:
                summaries.append(self.summarize_file(path))
        return summaries

    def summarize_file(self, path: str | Path) -> FileSummary:
        safe = self.workspace.safe_path(path)
        text = safe.read_text(errors="ignore")
        if safe.suffix == ".py":
            return self._python_summary(safe, text)
        return self._js_ts_summary(safe, text)

    def _python_summary(self, path: Path, text: str) -> FileSummary:
        imports: list[str] = []
        functions: list[Symbol] = []
        classes: list[Symbol] = []
        try:
            tree = ast.parse(text)
        except SyntaxError:
            tree = ast.Module(body=[], type_ignores=[])
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                imports.append(ast.unparse(node))
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                functions.append(Symbol(node.name, "function", node.lineno))
            elif isinstance(node, ast.ClassDef):
                classes.append(Symbol(node.name, "class", node.lineno))
        return FileSummary(
            file=self.workspace.relative(path),
            summary=f"Python file with {len(classes)} classes and {len(functions)} functions.",
            imports=imports,
            functions=functions,
            classes=classes,
        )

    def _js_ts_summary(self, path: Path, text: str) -> FileSummary:
        imports = re.findall(r"^\s*import\s+.+$", text, flags=re.MULTILINE)
        functions = [
            Symbol(match.group(1), "function", text[: match.start()].count("\n") + 1)
            for match in re.finditer(r"(?:function\s+|const\s+|let\s+|var\s+)([A-Za-z_][\w]*)", text)
        ]
        classes = [
            Symbol(match.group(1), "class", text[: match.start()].count("\n") + 1)
            for match in re.finditer(r"class\s+([A-Za-z_][\w]*)", text)
        ]
        return FileSummary(
            file=self.workspace.relative(path),
            summary=f"JS/TS file with {len(classes)} classes and {len(functions)} functions.",
            imports=imports,
            functions=functions,
            classes=classes,
        )


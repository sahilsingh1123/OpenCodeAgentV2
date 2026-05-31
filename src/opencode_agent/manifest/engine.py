from __future__ import annotations

from dataclasses import dataclass

from opencode_agent.workspace import Workspace


@dataclass(frozen=True)
class Manifest:
    path: str
    content: str


class ManifestEngine:
    filenames = ("OPENCODE.md", "AGENTS.md", "CLAUDE.md")

    def __init__(self, workspace: Workspace) -> None:
        self.workspace = workspace

    def load(self) -> list[Manifest]:
        manifests: list[Manifest] = []
        for filename in self.filenames:
            path = self.workspace.root / filename
            if path.exists():
                manifests.append(Manifest(path=filename, content=path.read_text()))
        return manifests


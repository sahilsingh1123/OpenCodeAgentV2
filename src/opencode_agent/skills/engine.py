from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Skill:
    name: str
    content: str
    path: Path


class SkillsEngine:
    def __init__(self, roots: list[Path]) -> None:
        self.roots = roots

    def load(self, name: str) -> Skill:
        for root in self.roots:
            path = root / name / "SKILL.md"
            if path.exists():
                return Skill(name=name, content=path.read_text(), path=path)
        raise FileNotFoundError(f"Skill not found: {name}")

    def list(self) -> list[str]:
        names: list[str] = []
        for root in self.roots:
            if root.exists():
                names.extend(path.name for path in root.iterdir() if (path / "SKILL.md").exists())
        return sorted(set(names))


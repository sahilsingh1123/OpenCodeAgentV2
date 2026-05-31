from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class EditOperation:
    path: str
    old: str
    new: str


@dataclass(frozen=True)
class FileChange:
    path: str
    before: str
    after: str


@dataclass(frozen=True)
class Patch:
    operations: list[EditOperation] = field(default_factory=list)


class CodeEditingEngine:
    def apply_to_text(self, text: str, operation: EditOperation) -> str:
        if operation.old not in text:
            raise ValueError(f"Old text not found for {operation.path}")
        return text.replace(operation.old, operation.new, 1)


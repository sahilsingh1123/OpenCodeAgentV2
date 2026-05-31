from __future__ import annotations

from typing import Literal

from opencode_agent.security.commands import CommandAssessment


PermissionMode = Literal["read_only", "ask", "auto", "full_auto"]


class PermissionDenied(PermissionError):
    pass


class PermissionPolicy:
    def __init__(self, mode: PermissionMode = "ask") -> None:
        self.mode = mode

    def ensure_file_write(self) -> None:
        if self.mode == "read_only":
            raise PermissionDenied("File writes are disabled in read_only mode")

    def ensure_command(self, assessment: CommandAssessment, approved: bool = False) -> None:
        if self.mode == "read_only":
            raise PermissionDenied("Command execution is disabled in read_only mode")
        if self.mode == "full_auto":
            return
        if self.mode == "auto" and assessment.risk in {"low", "medium"}:
            return
        if approved:
            return
        raise PermissionDenied(f"Command requires approval: {assessment.reason}")


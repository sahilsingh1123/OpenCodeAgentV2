from __future__ import annotations

import shlex
from dataclasses import dataclass
from typing import Literal


Risk = Literal["low", "medium", "high", "blocked"]


@dataclass(frozen=True)
class CommandAssessment:
    command: str
    risk: Risk
    reason: str


class CommandSecurity:
    destructive = {"rm", "rmdir", "mkfs", "shutdown", "reboot", "dd"}
    network = {"curl", "wget", "scp", "ssh", "nc", "ncat"}
    package_managers = {"pip", "npm", "pnpm", "yarn", "brew", "uv"}

    def assess(self, command: str) -> CommandAssessment:
        try:
            parts = shlex.split(command)
        except ValueError as exc:
            return CommandAssessment(command, "blocked", f"Invalid shell syntax: {exc}")
        if not parts:
            return CommandAssessment(command, "low", "Empty command")
        executable = parts[0]
        if executable in self.destructive:
            return CommandAssessment(command, "high", f"Destructive executable: {executable}")
        if executable in self.network:
            return CommandAssessment(command, "medium", f"Network-capable executable: {executable}")
        if executable in self.package_managers:
            return CommandAssessment(command, "medium", f"Dependency-changing executable: {executable}")
        if ">" in parts or ">>" in parts:
            return CommandAssessment(command, "medium", "Shell redirection can overwrite files")
        return CommandAssessment(command, "low", "No risky pattern detected")


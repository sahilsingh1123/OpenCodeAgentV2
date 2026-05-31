from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ReviewFinding:
    severity: str
    message: str
    file: str | None = None
    line: int | None = None


class ReviewerAgent:
    def review_diff(self, diff: str) -> list[ReviewFinding]:
        findings: list[ReviewFinding] = []
        if "print(" in diff:
            findings.append(ReviewFinding("warning", "Debug print detected in diff"))
        if "TODO" in diff:
            findings.append(ReviewFinding("info", "TODO marker left in diff"))
        return findings


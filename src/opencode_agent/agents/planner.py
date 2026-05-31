from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PlanStep:
    step: int
    action: str
    status: str = "pending"


class PlannerAgent:
    def plan(self, task: str) -> list[PlanStep]:
        actions = [
            "Inspect repository and project guidance",
            "Gather relevant context",
            "Design the smallest production-grade change",
            "Implement changes",
            "Run focused tests",
            "Review results and summarize",
        ]
        if any(word in task.lower() for word in ["bug", "fail", "fix"]):
            actions.insert(2, "Reproduce or inspect the failure")
        return [PlanStep(index + 1, action) for index, action in enumerate(actions)]


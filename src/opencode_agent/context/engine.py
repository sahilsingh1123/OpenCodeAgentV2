from __future__ import annotations

from dataclasses import dataclass

from opencode_agent.rag import LocalRAGEngine
from opencode_agent.repository import FileSummary


@dataclass(frozen=True)
class ContextItem:
    source: str
    content: str
    score: float
    tokens: int


class ContextEngine:
    def __init__(self, rag: LocalRAGEngine, token_budget: int = 6000) -> None:
        self.rag = rag
        self.token_budget = token_budget

    def build(self, query: str, repository: list[FileSummary]) -> list[ContextItem]:
        items = [
            ContextItem(
                source=result.document.metadata.get("file", result.document.id),
                content=result.document.text,
                score=result.score,
                tokens=self._estimate_tokens(result.document.text),
            )
            for result in self.rag.search(query, limit=20)
        ]
        if not items:
            items = [
                ContextItem(summary.file, summary.summary, 0.1, self._estimate_tokens(summary.summary))
                for summary in repository[:20]
            ]
        selected: list[ContextItem] = []
        total = 0
        for item in sorted(items, key=lambda x: x.score, reverse=True):
            if total + item.tokens > self.token_budget:
                continue
            selected.append(item)
            total += item.tokens
        return selected

    def _estimate_tokens(self, text: str) -> int:
        return max(1, len(text) // 4)


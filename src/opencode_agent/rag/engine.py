from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass


@dataclass(frozen=True)
class Document:
    id: str
    text: str
    metadata: dict[str, str]


@dataclass(frozen=True)
class SearchResult:
    document: Document
    score: float


class LocalRAGEngine:
    def __init__(self) -> None:
        self._documents: dict[str, Document] = {}

    def upsert(self, documents: list[Document]) -> None:
        for document in documents:
            self._documents[document.id] = document

    def search(self, query: str, limit: int = 5) -> list[SearchResult]:
        query_vec = self._vectorize(query)
        scored: list[SearchResult] = []
        for document in self._documents.values():
            score = self._cosine(query_vec, self._vectorize(document.text))
            if score > 0:
                scored.append(SearchResult(document, score))
        return sorted(scored, key=lambda item: item.score, reverse=True)[:limit]

    def _vectorize(self, text: str) -> Counter[str]:
        return Counter(re.findall(r"[A-Za-z_][A-Za-z0-9_]+", text.lower()))

    def _cosine(self, left: Counter[str], right: Counter[str]) -> float:
        if not left or not right:
            return 0.0
        overlap = set(left) & set(right)
        numerator = sum(left[t] * right[t] for t in overlap)
        left_norm = math.sqrt(sum(v * v for v in left.values()))
        right_norm = math.sqrt(sum(v * v for v in right.values()))
        return numerator / (left_norm * right_norm)


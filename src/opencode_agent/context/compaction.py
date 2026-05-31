from __future__ import annotations

from opencode_agent.context.engine import ContextItem


class ContextCompactor:
    def compact(self, items: list[ContextItem], token_budget: int) -> list[ContextItem]:
        seen: set[str] = set()
        compacted: list[ContextItem] = []
        total = 0
        for item in sorted(items, key=lambda value: value.score, reverse=True):
            key = item.content.strip()
            if key in seen:
                continue
            seen.add(key)
            content = item.content
            tokens = item.tokens
            if total + tokens > token_budget:
                allowed_chars = max(0, (token_budget - total) * 4)
                content = content[:allowed_chars]
                tokens = max(1, len(content) // 4)
            if content:
                compacted.append(ContextItem(item.source, content, item.score, tokens))
                total += tokens
            if total >= token_budget:
                break
        return compacted


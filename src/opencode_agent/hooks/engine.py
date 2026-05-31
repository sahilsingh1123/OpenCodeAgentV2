from __future__ import annotations

from collections import defaultdict
from collections.abc import Awaitable, Callable
from typing import Any


Hook = Callable[[dict[str, Any]], Awaitable[None] | None]


class HooksEngine:
    def __init__(self) -> None:
        self._hooks: dict[str, list[Hook]] = defaultdict(list)

    def register(self, name: str, hook: Hook) -> None:
        self._hooks[name].append(hook)

    async def run(self, name: str, payload: dict[str, Any]) -> None:
        for hook in self._hooks.get(name, []):
            result = hook(payload)
            if result is not None:
                await result


from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from typing import TypeVar


T = TypeVar("T")


class RetryPolicy:
    def __init__(self, attempts: int = 3, base_delay: float = 0.25) -> None:
        self.attempts = attempts
        self.base_delay = base_delay

    async def run(self, fn: Callable[[], Awaitable[T]]) -> T:
        last_error: BaseException | None = None
        for attempt in range(self.attempts):
            try:
                return await fn()
            except (TimeoutError, ConnectionError, OSError) as exc:
                last_error = exc
                if attempt == self.attempts - 1:
                    break
                await asyncio.sleep(self.base_delay * (2**attempt))
        assert last_error is not None
        raise last_error


from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path


@dataclass(frozen=True)
class Memory:
    scope: str
    key: str
    value: str
    updated_at: str


class MemoryEngine:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._init()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.path)

    def _init(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                create table if not exists memories (
                    scope text not null,
                    key text not null,
                    value text not null,
                    updated_at text not null,
                    primary key (scope, key)
                )
                """
            )

    def set(self, scope: str, key: str, value: str) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                insert into memories(scope, key, value, updated_at)
                values (?, ?, ?, ?)
                on conflict(scope, key) do update set
                    value = excluded.value,
                    updated_at = excluded.updated_at
                """,
                (scope, key, value, datetime.now(UTC).isoformat()),
            )

    def get(self, scope: str, key: str) -> Memory | None:
        with self._connect() as conn:
            row = conn.execute(
                "select scope, key, value, updated_at from memories where scope = ? and key = ?",
                (scope, key),
            ).fetchone()
        return Memory(*row) if row else None

    def list(self, scope: str | None = None) -> list[Memory]:
        query = "select scope, key, value, updated_at from memories"
        args: tuple[str, ...] = ()
        if scope:
            query += " where scope = ?"
            args = (scope,)
        query += " order by updated_at desc"
        with self._connect() as conn:
            rows = conn.execute(query, args).fetchall()
        return [Memory(*row) for row in rows]


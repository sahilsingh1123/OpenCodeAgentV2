from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import uuid4


@dataclass(frozen=True)
class SessionEvent:
    session_id: str
    kind: str
    payload: dict[str, Any]
    created_at: str


class SessionStore:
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
                create table if not exists session_events (
                    id text primary key,
                    session_id text not null,
                    kind text not null,
                    payload text not null,
                    created_at text not null
                )
                """
            )

    def append(self, session_id: str, kind: str, payload: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                "insert into session_events values (?, ?, ?, ?, ?)",
                (
                    str(uuid4()),
                    session_id,
                    kind,
                    json.dumps(payload, sort_keys=True),
                    datetime.now(UTC).isoformat(),
                ),
            )

    def list_events(self, session_id: str) -> list[SessionEvent]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                select session_id, kind, payload, created_at
                from session_events
                where session_id = ?
                order by created_at asc
                """,
                (session_id,),
            ).fetchall()
        return [
            SessionEvent(session_id=row[0], kind=row[1], payload=json.loads(row[2]), created_at=row[3])
            for row in rows
        ]


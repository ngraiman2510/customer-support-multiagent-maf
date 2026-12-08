from __future__ import annotations

import sqlite3
from datetime import UTC, datetime
from pathlib import Path


class SupportStore:
    """Small local SQLite transcript and evaluation store."""

    def __init__(self, path: str | Path | None = None) -> None:
        project_root = Path(__file__).resolve().parent.parent
        self.path = Path(path) if path else project_root / "data" / "support.db"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.execute("""CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
                content TEXT NOT NULL,
                department TEXT,
                status TEXT,
                evaluation TEXT,
                created_at TEXT NOT NULL
            )""")

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path, timeout=10)
        conn.row_factory = sqlite3.Row
        return conn

    def save_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
        *,
        department: str | None = None,
        status: str | None = None,
        evaluation: str | None = None,
    ) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO messages(conversation_id, role, content, department, status, evaluation, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    conversation_id,
                    role,
                    content,
                    department,
                    status,
                    evaluation,
                    datetime.now(UTC).isoformat(),
                ),
            )

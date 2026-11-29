"""SQLite knowledge storage with FTS5 and a safe LIKE fallback."""

import re
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path


_TOKEN_RE = re.compile(r"[^\W_]+", re.UNICODE)


class KnowledgeStore:
    def __init__(self, database_path: Path):
        self.database_path = Path(database_path)
        self.search_engine = "like"

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def initialize(self) -> None:
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.execute("PRAGMA journal_mode = WAL")
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS knowledge_documents (
                    rowid INTEGER PRIMARY KEY AUTOINCREMENT,
                    id TEXT NOT NULL UNIQUE,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    source TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL
                )
                """
            )
            try:
                connection.execute(
                    """
                    CREATE VIRTUAL TABLE IF NOT EXISTS knowledge_fts
                    USING fts5(title, content, source,
                               content='knowledge_documents',
                               content_rowid='rowid',
                               tokenize='unicode61')
                    """
                )
                connection.executescript(
                    """
                    CREATE TRIGGER IF NOT EXISTS knowledge_ai
                    AFTER INSERT ON knowledge_documents BEGIN
                      INSERT INTO knowledge_fts(rowid, title, content, source)
                      VALUES (new.rowid, new.title, new.content, new.source);
                    END;
                    CREATE TRIGGER IF NOT EXISTS knowledge_ad
                    AFTER DELETE ON knowledge_documents BEGIN
                      INSERT INTO knowledge_fts(
                        knowledge_fts, rowid, title, content, source
                      ) VALUES ('delete', old.rowid, old.title, old.content, old.source);
                    END;
                    CREATE TRIGGER IF NOT EXISTS knowledge_au
                    AFTER UPDATE ON knowledge_documents BEGIN
                      INSERT INTO knowledge_fts(
                        knowledge_fts, rowid, title, content, source
                      ) VALUES ('delete', old.rowid, old.title, old.content, old.source);
                      INSERT INTO knowledge_fts(rowid, title, content, source)
                      VALUES (new.rowid, new.title, new.content, new.source);
                    END;
                    """
                )
                self.search_engine = "fts5"
            except sqlite3.OperationalError:
                # Some embedded SQLite builds omit FTS5. The app remains usable.
                self.search_engine = "like"

    def count_documents(self) -> int:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT COUNT(*) AS total FROM knowledge_documents"
            ).fetchone()
        return int(row["total"])

    def add_document(
        self, title: str, content: str, source: str = "", document_id: str | None = None
    ) -> str:
        title = title.strip()
        content = content.strip()
        if not title or not content:
            raise ValueError("title and content must not be empty")
        if len(title) > 300 or len(content) > 100_000 or len(source) > 2_000:
            raise ValueError("document exceeds the allowed size")
        identifier = document_id or str(uuid.uuid4())
        created_at = datetime.now(timezone.utc).isoformat()
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO knowledge_documents(id, title, content, source, created_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    title=excluded.title,
                    content=excluded.content,
                    source=excluded.source,
                    created_at=excluded.created_at
                """,
                (identifier, title, content, source.strip(), created_at),
            )
        return identifier

    def search(self, query: str, limit: int = 6) -> list[dict]:
        tokens = _TOKEN_RE.findall(query.strip())
        if not tokens:
            return []
        limit = max(1, min(int(limit), 20))
        with self._connect() as connection:
            if self.search_engine == "fts5":
                # Quote every token so user input cannot inject FTS operators.
                expression = " AND ".join(
                    '"' + token.replace('"', '""') + '"' for token in tokens
                )
                rows = connection.execute(
                    """
                    SELECT d.id, d.title, d.content, d.source, d.created_at,
                           bm25(knowledge_fts) AS rank
                    FROM knowledge_fts
                    JOIN knowledge_documents AS d ON d.rowid = knowledge_fts.rowid
                    WHERE knowledge_fts MATCH ?
                    ORDER BY rank
                    LIMIT ?
                    """,
                    (expression, limit),
                ).fetchall()
            else:
                conditions = " AND ".join("content LIKE ?" for _ in tokens)
                params = [f"%{token}%" for token in tokens] + [limit]
                rows = connection.execute(
                    f"""
                    SELECT id, title, content, source, created_at
                    FROM knowledge_documents
                    WHERE {conditions}
                    ORDER BY created_at DESC
                    LIMIT ?
                    """,
                    params,
                ).fetchall()
        return [dict(row) for row in rows]

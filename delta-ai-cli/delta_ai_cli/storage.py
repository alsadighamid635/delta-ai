"""Small, dependency-free local state and audit storage."""
from __future__ import annotations

import os
import sqlite3
from contextlib import closing
from pathlib import Path


def data_dir() -> Path:
    configured = os.environ.get("DELTA_AI_DATA_DIR")
    if configured:
        return Path(configured).expanduser()
    return Path.home() / ".local" / "share" / "delta-ai"


def connect() -> sqlite3.Connection:
    directory = data_dir()
    directory.mkdir(parents=True, exist_ok=True)
    database = directory / "delta-ai-cli.sqlite3"
    connection = sqlite3.connect(str(database))
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute(
        "CREATE TABLE IF NOT EXISTS audit_log ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "event TEXT NOT NULL, details TEXT NOT NULL DEFAULT '', "
        "created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
    )
    connection.commit()
    return connection


def record_event(event: str, details: str = "") -> None:
    with closing(connect()) as connection:
        with connection:
            connection.execute(
                "INSERT INTO audit_log(event, details) VALUES (?, ?)",
                (event, details[:1000]),
            )


def event_count() -> int:
    with closing(connect()) as connection:
        row = connection.execute("SELECT COUNT(*) FROM audit_log").fetchone()
        return int(row[0]) if row else 0

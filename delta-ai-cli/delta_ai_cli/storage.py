"""Local SQLite state, schema migrations, backup and restore helpers."""
from __future__ import annotations

import os
import sqlite3
from contextlib import closing
from pathlib import Path


SCHEMA_VERSION = 2
DATABASE_NAME = "delta-ai-cli.sqlite3"


def data_dir() -> Path:
    configured = os.environ.get("DELTA_AI_DATA_DIR")
    if configured:
        return Path(configured).expanduser()
    return Path.home() / ".local" / "share" / "delta-ai"


def database_path() -> Path:
    return data_dir() / DATABASE_NAME


def _migrate(connection: sqlite3.Connection) -> None:
    version = int(connection.execute("PRAGMA user_version").fetchone()[0])
    if version > SCHEMA_VERSION:
        raise RuntimeError(
            "Database schema {0} is newer than supported schema {1}".format(
                version, SCHEMA_VERSION
            )
        )

    if version < 1:
        with connection:
            connection.execute(
                "CREATE TABLE IF NOT EXISTS audit_log ("
                "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                "event TEXT NOT NULL, details TEXT NOT NULL DEFAULT '', "
                "created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
            )
            connection.execute("PRAGMA user_version = 1")
        version = 1

    if version < 2:
        with connection:
            connection.execute(
                "CREATE TABLE IF NOT EXISTS knowledge_items ("
                "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                "title TEXT NOT NULL, content TEXT NOT NULL, "
                "item_type TEXT NOT NULL DEFAULT 'note', "
                "created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, "
                "updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
            )
            connection.execute(
                "CREATE TABLE IF NOT EXISTS knowledge_sources ("
                "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                "item_id INTEGER NOT NULL REFERENCES knowledge_items(id) ON DELETE CASCADE, "
                "source_type TEXT NOT NULL DEFAULT 'unknown', "
                "reference TEXT NOT NULL DEFAULT '', "
                "trust_level TEXT NOT NULL DEFAULT 'unverified', "
                "created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
            )
            connection.execute(
                "CREATE TABLE IF NOT EXISTS knowledge_tags ("
                "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                "name TEXT NOT NULL UNIQUE)"
            )
            connection.execute(
                "CREATE TABLE IF NOT EXISTS knowledge_item_tags ("
                "item_id INTEGER NOT NULL REFERENCES knowledge_items(id) ON DELETE CASCADE, "
                "tag_id INTEGER NOT NULL REFERENCES knowledge_tags(id) ON DELETE CASCADE, "
                "PRIMARY KEY (item_id, tag_id))"
            )
            connection.execute("PRAGMA user_version = 2")


def connect() -> sqlite3.Connection:
    directory = data_dir()
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(directory, 0o700)
    connection = sqlite3.connect(str(database_path()))
    os.chmod(database_path(), 0o600)
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        _migrate(connection)
    except Exception:
        connection.close()
        raise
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


def _reserve_private_file(path: Path) -> None:
    descriptor = os.open(str(path), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    os.close(descriptor)


def _integrity_check(connection: sqlite3.Connection) -> None:
    result = connection.execute("PRAGMA integrity_check").fetchone()
    if not result or result[0] != "ok":
        raise sqlite3.DatabaseError("SQLite integrity check failed")


def backup_database(destination: str | Path) -> Path:
    """Create a consistent SQLite backup; never overwrite an existing path."""
    target = Path(destination).expanduser()
    if not target.parent.is_dir():
        raise FileNotFoundError("Backup directory does not exist: {0}".format(target.parent))
    _reserve_private_file(target)
    try:
        with closing(connect()) as source:
            with closing(sqlite3.connect(str(target))) as backup:
                source.backup(backup)
                _integrity_check(backup)
    except Exception:
        target.unlink(missing_ok=True)
        raise
    return target


def restore_database(source_path: str | Path, destination: str | Path) -> Path:
    """Restore a backup into a new database file without replacing live data."""
    source_file = Path(source_path).expanduser()
    target = Path(destination).expanduser()
    if not source_file.is_file():
        raise FileNotFoundError("Backup file does not exist: {0}".format(source_file))
    if not target.parent.is_dir():
        raise FileNotFoundError("Restore directory does not exist: {0}".format(target.parent))
    with closing(sqlite3.connect(source_file.resolve().as_uri() + "?mode=ro", uri=True)) as source:
        _integrity_check(source)
        source_version = int(source.execute("PRAGMA user_version").fetchone()[0])
        if source_version > SCHEMA_VERSION:
            raise RuntimeError("Backup schema is newer than this Delta AI version")
        with target.open("xb"):
            pass
        try:
            with closing(sqlite3.connect(str(target))) as restored:
                source.backup(restored)
                restored.execute("PRAGMA foreign_keys = ON")
                _migrate(restored)
                _integrity_check(restored)
        except Exception:
            target.unlink(missing_ok=True)
            raise
    return target

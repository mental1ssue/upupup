import sqlite3
from datetime import datetime, timezone

from news.config import DATABASE_PATH

_SCHEMA = """
CREATE TABLE IF NOT EXISTS news (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    url TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    summary TEXT,
    source TEXT NOT NULL,
    published_at TEXT,
    collected_at TEXT NOT NULL
)
"""


def connect() -> sqlite3.Connection:
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    with connect() as connection:
        connection.execute(_SCHEMA)
        connection.commit()


def save_items(items: list[tuple[str, str, str, str, str | None]]) -> int:
    collected_at = datetime.now(timezone.utc).isoformat()
    rows = [
        (url, title, summary, source, published_at, collected_at)
        for url, title, summary, source, published_at in items
    ]
    with connect() as connection:
        before = connection.total_changes
        connection.executemany(
            """
            INSERT OR IGNORE INTO news (url, title, summary, source, published_at, collected_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            rows,
        )
        connection.commit()
        return connection.total_changes - before

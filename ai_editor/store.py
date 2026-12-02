import sqlite3
from datetime import datetime, timezone

from news.config import DATABASE_PATH
from news.db import init_db as init_news_db

from ai_editor.models import Analysis, NewsDraft

_SCHEMA = """
CREATE TABLE IF NOT EXISTS ai_reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    news_id INTEGER NOT NULL,
    url TEXT NOT NULL,
    provider TEXT NOT NULL,
    model TEXT NOT NULL,
    topic TEXT NOT NULL,
    cs2_relevance TEXT NOT NULL,
    importance TEXT NOT NULL,
    credibility TEXT NOT NULL,
    has_confirmation INTEGER NOT NULL,
    decision_reason TEXT NOT NULL,
    post_text TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (news_id) REFERENCES news (id)
)
"""


def connect() -> sqlite3.Connection:
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db() -> None:
    init_news_db()
    with connect() as connection:
        connection.execute(_SCHEMA)
        connection.commit()


def news_without_review(limit: int) -> list[NewsDraft]:
    init_db()
    with connect() as connection:
        rows = connection.execute(
            """
            SELECT news.id, news.title, news.summary, news.url, news.source
            FROM news
            LEFT JOIN ai_reviews ON ai_reviews.news_id = news.id
            WHERE ai_reviews.id IS NULL
            ORDER BY news.id
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [
        NewsDraft(
            news_id=row["id"],
            title=row["title"],
            text=row["summary"] or "",
            url=row["url"],
            source=row["source"],
        )
        for row in rows
    ]


def save_review(
    item: NewsDraft,
    analysis: Analysis,
    provider: str,
    model: str,
) -> int:
    init_db()
    with connect() as connection:
        cursor = connection.execute(
            """
            INSERT INTO ai_reviews (
                news_id, url, provider, model, topic, cs2_relevance, importance,
                credibility, has_confirmation, decision_reason, post_text, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                item.news_id,
                item.url,
                provider,
                model,
                analysis.topic,
                analysis.cs2_relevance,
                analysis.importance,
                analysis.credibility,
                int(analysis.has_confirmation),
                analysis.decision_reason,
                analysis.post_text,
                datetime.now(timezone.utc).isoformat(),
            ),
        )
        connection.commit()
        return int(cursor.lastrowid)

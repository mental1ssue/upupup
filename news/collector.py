import logging
import re
import socket
from datetime import datetime, timezone
from html import unescape

import feedparser

from news.config import REQUEST_TIMEOUT_SECONDS, USER_AGENT
from news.db import init_db, save_items
from news.sources import Source, SOURCES

logger = logging.getLogger(__name__)

_TAGS = re.compile(r"<[^>]+>")
_SPACES = re.compile(r"\s+")


def _plain(value: str, limit: int = 500) -> str:
    text = _TAGS.sub(" ", value or "")
    text = unescape(text)
    text = _SPACES.sub(" ", text).strip()
    return text[:limit]


def _published(entry: feedparser.FeedParserDict) -> str | None:
    parsed = entry.get("published_parsed") or entry.get("updated_parsed")
    if parsed:
        return datetime(*parsed[:6], tzinfo=timezone.utc).isoformat()
    raw = entry.get("published") or entry.get("updated")
    return str(raw) if raw else None


def _entries(source: Source) -> list[tuple[str, str, str, str, str | None]]:
    socket.setdefaulttimeout(REQUEST_TIMEOUT_SECONDS)
    parsed = feedparser.parse(
        source.url,
        agent=USER_AGENT,
        request_headers={"User-Agent": USER_AGENT},
    )
    if getattr(parsed, "bozo", False) and not parsed.entries:
        raise RuntimeError(getattr(parsed, "bozo_exception", "лента не разобрана"))

    items: list[tuple[str, str, str, str, str | None]] = []
    for entry in parsed.entries:
        url = _plain(str(entry.get("link") or ""), limit=2000)
        title = _plain(str(entry.get("title") or ""))
        if not url or not title:
            continue
        summary = _plain(str(entry.get("summary") or entry.get("description") or ""))
        items.append((url, title, summary, source.name, _published(entry)))
    return items


def collect_once() -> int:
    init_db()
    collected: list[tuple[str, str, str, str, str | None]] = []
    for source in SOURCES:
        try:
            items = _entries(source)
        except Exception:
            logger.exception("Не удалось прочитать %s", source.name)
            continue
        logger.info("%s: получено %s", source.name, len(items))
        collected.extend(items)
    added = save_items(collected)
    logger.info("Новых записей: %s", added)
    return added

import logging
import time

from news.collector import collect_once
from news.config import FETCH_INTERVAL_SECONDS

logger = logging.getLogger(__name__)


def run() -> None:
    logger.info(
        "Сбор новостей CS2 запущен, интервал %s минут",
        FETCH_INTERVAL_SECONDS // 60,
    )
    while True:
        started = time.monotonic()
        try:
            collect_once()
        except Exception:
            logger.exception("Сбор завершился с ошибкой")
        elapsed = time.monotonic() - started
        time.sleep(max(0, FETCH_INTERVAL_SECONDS - elapsed))

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = ROOT_DIR / "news.db"
FETCH_INTERVAL_SECONDS = 30 * 60
USER_AGENT = "UP-NEWS/1.0"
REQUEST_TIMEOUT_SECONDS = 20

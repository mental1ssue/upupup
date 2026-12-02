import logging
import sys

from dotenv import load_dotenv

from ai_editor.config import AISettings
from ai_editor.editor import Editor
from ai_editor.errors import ModelNotConfigured
from ai_editor.provider import create_language_model
from ai_editor.store import init_db


def main() -> None:
    load_dotenv()
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )
    init_db()
    settings = AISettings.from_env()
    try:
        model = create_language_model(settings)
    except ModelNotConfigured as error:
        print(error, file=sys.stderr)
        print("Анализ не запускался. Новости и бот не изменялись.", file=sys.stderr)
        raise SystemExit(1) from error

    saved = Editor(model).review_pending()
    logging.info("Сохранено разборов: %s", saved)


if __name__ == "__main__":
    main()

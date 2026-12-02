import logging

from ai_editor.models import NewsDraft
from ai_editor.parsing import parse_analysis
from ai_editor.prompt import SYSTEM_PROMPT, build_user_prompt
from ai_editor.provider import LanguageModel
from ai_editor.store import news_without_review, save_review

logger = logging.getLogger(__name__)


class Editor:
    def __init__(self, model: LanguageModel) -> None:
        self.model = model

    def review(self, item: NewsDraft) -> int:
        raw = self.model.complete(SYSTEM_PROMPT, build_user_prompt(item))
        analysis = parse_analysis(raw)
        return save_review(item, analysis, self.model.name, self.model.model)

    def review_pending(self, limit: int = 20) -> int:
        saved = 0
        for item in news_without_review(limit):
            try:
                self.review(item)
            except Exception:
                logger.exception("Новость %s не разобрана", item.news_id)
                continue
            saved += 1
        return saved

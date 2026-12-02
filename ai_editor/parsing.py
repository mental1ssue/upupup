import json

from ai_editor.errors import InvalidModelResponse
from ai_editor.models import Analysis

_RELEVANCE = {"нет", "низкая", "средняя", "высокая"}
_IMPORTANCE = {"низкая", "средняя", "высокая"}
_CREDIBILITY = {"низкая", "средняя", "высокая", "неизвестно"}
_FIELDS = (
    "topic",
    "cs2_relevance",
    "importance",
    "credibility",
    "has_confirmation",
    "decision_reason",
    "post_text",
)


def parse_analysis(raw: str) -> Analysis:
    payload = _load_object(raw)
    missing = [field for field in _FIELDS if field not in payload]
    if missing:
        raise InvalidModelResponse("В ответе модели нет полей: " + ", ".join(missing))

    relevance = payload["cs2_relevance"]
    importance = payload["importance"]
    credibility = payload["credibility"]
    confirmation = payload["has_confirmation"]
    if relevance not in _RELEVANCE or importance not in _IMPORTANCE or credibility not in _CREDIBILITY:
        raise InvalidModelResponse("Модель вернула оценку вне заданной шкалы.")
    if not isinstance(confirmation, bool):
        raise InvalidModelResponse("Поле has_confirmation должно быть true или false.")

    topic = _text(payload["topic"], "topic")
    reason = _text(payload["decision_reason"], "decision_reason")
    post = payload["post_text"]
    if not isinstance(post, str):
        raise InvalidModelResponse("Поле post_text должно быть строкой.")
    return Analysis(
        topic=topic,
        cs2_relevance=relevance,
        importance=importance,
        credibility=credibility,
        has_confirmation=confirmation,
        decision_reason=reason,
        post_text=post.strip(),
    )


def _load_object(raw: str) -> dict:
    text = raw.strip()
    if text.startswith("```"):
        text = text.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    try:
        payload = json.loads(text)
    except json.JSONDecodeError as error:
        raise InvalidModelResponse("Модель вернула не JSON.") from error
    if not isinstance(payload, dict):
        raise InvalidModelResponse("JSON модели должен быть объектом.")
    return payload


def _text(value: object, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise InvalidModelResponse(f"Поле {field} должно быть непустой строкой.")
    return value.strip()

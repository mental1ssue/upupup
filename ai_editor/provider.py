from collections.abc import Callable
from typing import Protocol

from ai_editor.config import AISettings
from ai_editor.errors import ModelNotConfigured, UnknownProvider


class LanguageModel(Protocol):
    name: str
    model: str

    def complete(self, system: str, user: str) -> str:
        """Возвращает текст ответа модели. Разбор новости остаётся на стороне редакции."""


ProviderFactory = Callable[[AISettings], LanguageModel]
_REGISTRY: dict[str, ProviderFactory] = {}


def register_provider(name: str) -> Callable[[ProviderFactory], ProviderFactory]:
    def decorator(factory: ProviderFactory) -> ProviderFactory:
        _REGISTRY[name] = factory
        return factory

    return decorator


def available_providers() -> tuple[str, ...]:
    return tuple(sorted(_REGISTRY))


def create_language_model(settings: AISettings) -> LanguageModel:
    import ai_editor.providers  # регистрирует подключения, не вызывает API

    if not settings.configured():
        raise ModelNotConfigured(
            "Языковая модель не подключена. Укажите AI_API_BASE, AI_API_KEY и AI_MODEL."
        )
    try:
        factory = _REGISTRY[settings.provider]
    except KeyError as error:
        known = ", ".join(available_providers()) or "нет"
        raise UnknownProvider(
            f"Провайдер {settings.provider!r} не подключён. Доступны: {known}."
        ) from error
    return factory(settings)

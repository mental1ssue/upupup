class AIEditorError(Exception):
    """Ошибка редакции, при которой разбор новости не сохраняется."""


class ModelNotConfigured(AIEditorError):
    """В окружении нет адреса, ключа или имени модели."""


class UnknownProvider(AIEditorError):
    """В AI_PROVIDER указано имя, для которого нет подключения."""


class ModelRequestError(AIEditorError):
    """Запрос к API модели не выполнен."""


class InvalidModelResponse(AIEditorError):
    """Ответ модели не совпал с ожидаемой структурой разбора."""

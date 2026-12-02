import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from ai_editor.config import AISettings
from ai_editor.errors import ModelRequestError
from ai_editor.provider import register_provider


@register_provider("openai_compatible")
class OpenAICompatibleModel:
    """Любой API с тем же контрактом, что у chat completions. Запрос уходит только из complete()."""

    def __init__(self, settings: AISettings) -> None:
        self.name = "openai_compatible"
        self.model = settings.model
        self._api_base = settings.api_base
        self._api_key = settings.api_key
        self._timeout = settings.timeout_seconds

    def complete(self, system: str, user: str) -> str:
        request = Request(
            url=f"{self._api_base}/chat/completions",
            data=json.dumps(
                {
                    "model": self.model,
                    "temperature": 0.2,
                    "response_format": {"type": "json_object"},
                    "messages": [
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                }
            ).encode(),
            headers={
                "Authorization": f"Bearer {self._api_key}",
                "Content-Type": "application/json",
                "User-Agent": "UP-NEWS/1.0",
            },
            method="POST",
        )
        try:
            with urlopen(request, timeout=self._timeout) as response:
                payload = json.loads(response.read().decode())
        except HTTPError as error:
            raise ModelRequestError(f"API модели ответил статусом {error.code}.") from error
        except URLError as error:
            raise ModelRequestError("Не удалось связаться с API модели.") from error
        except json.JSONDecodeError as error:
            raise ModelRequestError("API модели вернул не JSON.") from error

        try:
            return str(payload["choices"][0]["message"]["content"])
        except (KeyError, IndexError, TypeError) as error:
            raise ModelRequestError("В ответе API нет текста сообщения.") from error

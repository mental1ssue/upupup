import os
from dataclasses import dataclass


@dataclass(frozen=True)
class AISettings:
    provider: str
    api_base: str
    api_key: str
    model: str
    timeout_seconds: int = 60

    @classmethod
    def from_env(cls) -> "AISettings":
        timeout = os.getenv("AI_TIMEOUT_SECONDS", "60").strip() or "60"
        return cls(
            provider=os.getenv("AI_PROVIDER", "openai_compatible").strip() or "openai_compatible",
            api_base=os.getenv("AI_API_BASE", "").strip().rstrip("/"),
            api_key=os.getenv("AI_API_KEY", "").strip(),
            model=os.getenv("AI_MODEL", "").strip(),
            timeout_seconds=int(timeout),
        )

    def configured(self) -> bool:
        return bool(self.api_base and self.api_key and self.model)

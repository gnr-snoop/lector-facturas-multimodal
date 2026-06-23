from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


class ConfigurationError(RuntimeError):
    pass


@dataclass(frozen=True)
class Settings:
    gemini_api_key: str
    gemini_model: str = "gemini-2.5-flash"
    api_host: str = "127.0.0.1"
    api_port: int = 8000

    @classmethod
    def from_env(cls) -> "Settings":
        load_dotenv()
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        if not api_key:
            raise ConfigurationError("GEMINI_API_KEY is required.")

        model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip() or "gemini-2.5-flash"
        host = os.getenv("API_HOST", "127.0.0.1").strip() or "127.0.0.1"
        port_value = os.getenv("API_PORT", "8000").strip() or "8000"

        try:
            port = int(port_value)
        except ValueError as exc:
            raise ConfigurationError("API_PORT must be an integer.") from exc

        return cls(
            gemini_api_key=api_key,
            gemini_model=model,
            api_host=host,
            api_port=port,
        )

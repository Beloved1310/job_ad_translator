"""All settings live here. Each one comes from an environment variable with a safe default."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    """The app's settings. Frozen, so nothing can change them while the app runs."""

    model_name: str
    timeout_seconds: int
    max_advert_chars: int
    gemini_api_key: str | None


def load_settings() -> Settings:
    """Read settings from environment variables, falling back to safe defaults."""
    return Settings(
        model_name=os.environ.get("GEMINI_MODEL", "gemini-3.8-flash"),
        timeout_seconds=int(os.environ.get("MODEL_TIMEOUT_SECONDS", "60")),
        max_advert_chars=int(os.environ.get("MAX_ADVERT_CHARS", "20000")),
        # The key is only ever read here and passed to the Gemini client.
        # It is never logged and never sent to the browser.
        gemini_api_key=os.environ.get("GEMINI_API_KEY"),
    )


settings = load_settings()

"""config.py: every setting the app needs, in one place.

WHAT IS IN HERE
  Settings          A frozen record of the settings: model name, timeout, limits, key.
  load_settings()   Reads each setting from the environment or the .env file,
                    with a safe default if it is not set.
  settings          The one Settings object the rest of the app imports.

HOW IT CONNECTS
  llm.py reads the model name, key, timeout and thinking level.
  service.py reads the maximum advert length. errors.py uses it in a message.

SOFTWARE SKILL -> AI ENGINEERING
  Ordinary config management. In AI work the model name, timeout and "thinking
  level" are config, not code: you swap models by changing one line in .env.
"""

import os
from dataclasses import dataclass

from dotenv import load_dotenv

# Read settings from the .env file in the project folder, if there is one.
# A variable already set in your shell wins over the same one in .env.
load_dotenv()


@dataclass(frozen=True)
class Settings:
    """The app's settings. Frozen, so nothing can change them while the app runs."""

    model_name: str
    timeout_seconds: int
    max_advert_chars: int
    thinking_level: str
    gemini_api_key: str | None


def load_settings() -> Settings:
    """Read settings from environment variables, falling back to safe defaults."""
    return Settings(
        model_name=os.environ.get("GEMINI_MODEL", "gemini-3.8-flash"),
        timeout_seconds=int(os.environ.get("MODEL_TIMEOUT_SECONDS", "60")),
        max_advert_chars=int(os.environ.get("MAX_ADVERT_CHARS", "20000")),
        # How hard the model thinks before answering: minimal, low, medium or high.
        # Pulling quotes from an advert is simple, so "low" keeps it well under the timeout.
        thinking_level=os.environ.get("GEMINI_THINKING_LEVEL", "low"),
        # The key is only ever read here and passed to the Gemini client.
        # It is never logged and never sent to the browser.
        gemini_api_key=os.environ.get("GEMINI_API_KEY"),
    )


settings = load_settings()

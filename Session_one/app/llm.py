"""llm.py: the only file that talks to the AI model (Gemini).

WHAT IS IN HERE
  load_system_prompt()   Reads prompts/system.txt: the model's standing instructions.
  read_usage(response)   Pulls the token counts (in and out) from Gemini's reply.
  GeminiClient           Wraps the Gemini SDK. Created once when the app starts.
    __init__(settings)   Sets up the client with our key, model name and 60s timeout.
    ask_model(advert)    Sends the advert and asks for JSON in the ModelOutput shape.
                         Returns (raw_text, usage). Any failure becomes ModelUnavailable.

HOW IT CONNECTS
  service.py calls ask_model(). The service does not know this is Gemini: any object
  with an ask_model() method will do, which is how the tests pass in a fake model.
  It returns raw text only. Deciding whether that text is usable is checks.py's job.

SOFTWARE SKILL -> AI ENGINEERING
  A wrapper around an external API, like one around a payment provider. Keeping the
  vendor in one file means you can swap models, add retrieval (RAG) or add tools here
  later without touching the rest of the app.

Checked against google-genai 3.7.0.
"""

from pathlib import Path

import httpx2
from google import genai
from google.genai import errors, types

from Session_one.app.config import Settings
from Session_one.app.errors import ModelUnavailable
from Session_one.app.schemas import ModelOutput, TokenUsage

SYSTEM_PROMPT_PATH = Path(__file__).parent / "prompts" / "system.txt"


def load_system_prompt() -> str:
    """Read the system prompt from prompts/system.txt."""
    return SYSTEM_PROMPT_PATH.read_text(encoding="utf-8")


def read_usage(response: types.GenerateContentResponse) -> TokenUsage:
    """Pull the input and output token counts out of a Gemini response."""
    usage = response.usage_metadata
    if usage is None:
        return TokenUsage(input_tokens=0, output_tokens=0)
    return TokenUsage(
        input_tokens=usage.prompt_token_count or 0,
        output_tokens=usage.candidates_token_count or 0,
    )


class GeminiClient:
    """Sends an advert to Gemini and returns the raw reply text and token usage."""

    def __init__(self, settings: Settings) -> None:
        """Create the Gemini client once, with our model name, key and timeout."""
        self.model_name = settings.model_name
        self.thinking_level = settings.thinking_level.upper()
        self.system_prompt = load_system_prompt()
        self.client: genai.Client | None = None
        if settings.gemini_api_key:
            # We pass the key ourselves so only GEMINI_API_KEY is ever used.
            # The SDK's timeout is in milliseconds.
            self.client = genai.Client(
                api_key=settings.gemini_api_key,
                http_options=types.HttpOptions(timeout=settings.timeout_seconds * 1000),
            )

    def ask_model(self, advert: str) -> tuple[str, TokenUsage]:
        """Send the advert to Gemini and return (raw_text, usage)."""
        if self.client is None:
            raise ModelUnavailable("GEMINI_API_KEY is not set")

        config = types.GenerateContentConfig(
            system_instruction=self.system_prompt,
            # Gemini structured output: ask for JSON in the ModelOutput shape.
            response_mime_type="application/json",
            response_schema=ModelOutput,
            # Less thinking means a faster answer. This task does not need deep reasoning.
            thinking_config=types.ThinkingConfig(thinking_level=self.thinking_level),
            # We give the model no tools yet, so switch off the SDK's automatic
            # function calling. Turn it back on in a later session when we add tools.
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        )
        # Wrap the advert in tags so the model can see where the data starts and ends.
        contents = f"<advert>\n{advert}\n</advert>"

        try:
            response = self.client.models.generate_content(
                model=self.model_name, contents=contents, config=config
            )
        except errors.APIError as error:
            # Gemini answered with an error: bad key, rate limit, server error...
            # error.status is Google's reason, e.g. DEADLINE_EXCEEDED or RESOURCE_EXHAUSTED.
            raise ModelUnavailable(f"Gemini API error {error.code} {error.status}") from error
        except httpx2.HTTPError as error:
            # We never got an answer: timeout or network problem.
            raise ModelUnavailable(f"Could not reach Gemini: {type(error).__name__}") from error

        return response.text or "", read_usage(response)

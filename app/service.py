"""The service: runs the translation steps in order. Knows nothing about HTTP."""

import logging
import time
from typing import Protocol

from app.checks import check_grounding, check_shape
from app.config import settings
from app.errors import EmptyAdvert, InputTooLong
from app.schemas import TokenUsage, TranslateResponse, Usage
from app.terms import explain_terms

logger = logging.getLogger("job_ad_translator")


class ModelClient(Protocol):
    """Anything with an ask_model method can be our model: Gemini, or a fake in tests."""

    def ask_model(self, advert: str) -> tuple[str, TokenUsage]: ...


def validate_advert(advert: str) -> None:
    """Raise an error if the advert is empty or too long."""
    if advert.strip() == "":
        raise EmptyAdvert("Advert is empty")
    if len(advert) > settings.max_advert_chars:
        raise InputTooLong(f"Advert has {len(advert)} characters")


def translate_advert(advert: str, model_client: ModelClient) -> TranslateResponse:
    """Translate one advert: validate, ask the model, check shape, check grounding, add terms."""
    validate_advert(advert)
    started = time.perf_counter()

    raw_text, tokens = model_client.ask_model(advert)
    data = check_shape(raw_text)
    data = check_grounding(data, advert)
    data["terms"] = explain_terms(data["terms"])

    time_ms = round((time.perf_counter() - started) * 1000)
    # One line per request. Numbers only: never the advert, never the key.
    logger.info(
        "translate tokens_in=%d tokens_out=%d time_ms=%d",
        tokens.input_tokens,
        tokens.output_tokens,
        time_ms,
    )

    usage = Usage(
        input_tokens=tokens.input_tokens, output_tokens=tokens.output_tokens, time_ms=time_ms
    )
    return TranslateResponse(**data, usage=usage)

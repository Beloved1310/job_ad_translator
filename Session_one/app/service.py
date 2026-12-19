"""service.py: runs the translation steps in order. The heart of the app.

WHAT IS IN HERE
  ModelClient                      The interface: anything with an ask_model(advert) method.
  validate_advert(advert)          Rejects empty or too-long adverts before we pay for a call.
  translate_advert(advert, model)  Runs the pipeline in order:
      1. validate_advert   (this file)    is the input OK?
      2. ask_model         (llm.py)       advert -> raw text + token counts
      3. check_shape       (checks.py)    raw text -> checked data, or BadModelOutput
      4. check_grounding   (checks.py)    flag any quote that is not in the advert
      5. explain_terms     (terms.py)     add plain explanations of the AI terms
    then logs one line (tokens in, tokens out, time) and returns a TranslateResponse.

HOW IT CONNECTS
  main.py calls translate_advert(). The model is passed in as a parameter
  (dependency injection): the real app passes GeminiClient, the tests pass FakeModel.
  Nothing in this file knows about HTTP or Gemini.

SOFTWARE SKILL -> AI ENGINEERING
  The service layer you already write. An "AI feature" is mostly an ordinary pipeline:
  one step calls a model, and the steps around it validate, check and measure.
"""

import logging
import time
from typing import Protocol

from Session_one.app.checks import check_grounding, check_shape
from Session_one.app.config import settings
from Session_one.app.errors import EmptyAdvert, InputTooLong
from Session_one.app.schemas import TokenUsage, TranslateResponse, Usage
from Session_one.app.terms import explain_terms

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

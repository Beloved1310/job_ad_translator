"""schemas.py: the shapes of our data, written as Pydantic models.

WHAT IS IN HERE
  TranslateRequest     What the browser sends: the advert text.
  Requirement          One requirement: a name, "must" or "nice", and the quote that proves it.
  ModelOutput          The exact JSON shape we ask the model to return.
  TokenUsage           Tokens in and tokens out for one model call.
  CheckedRequirement   A Requirement plus grounded=True/False after our check.
  ExplainedTerm        An AI term plus its plain explanation.
  Usage                Tokens plus total time in milliseconds.
  TranslateResponse    Everything the results page needs.

HOW IT CONNECTS
  llm.py sends ModelOutput to Gemini as the shape to follow.
  checks.py uses ModelOutput again to validate what actually came back.
  main.py uses TranslateRequest and TranslateResponse as the HTTP contract.

SOFTWARE SKILL -> AI ENGINEERING
  API contracts and typed data. With a model, the contract is used twice: once to
  tell the model what to return, and once to check that it did. Never skip the second.
"""

from typing import Literal

from pydantic import BaseModel

# ---------- 1. What the browser sends ----------


class TranslateRequest(BaseModel):
    """The advert text pasted into the page."""

    advert: str


# ---------- 2. What the model must return ----------


class Requirement(BaseModel):
    """One requirement from the advert, with the quote that proves it."""

    requirement: str
    type: Literal["must", "nice"]
    quote: str


class ModelOutput(BaseModel):
    """The exact JSON shape we ask the model for. We also use it to check the reply."""

    role: str
    what_they_do: str
    requirements: list[Requirement]
    terms: list[str]


class TokenUsage(BaseModel):
    """How many tokens went in and came out of one model call."""

    input_tokens: int
    output_tokens: int


# ---------- 3. What we send back to the browser ----------


class CheckedRequirement(Requirement):
    """A requirement after the grounding check. grounded=False means "flagged"."""

    grounded: bool


class ExplainedTerm(BaseModel):
    """An AI term and its plain engineering explanation."""

    term: str
    explanation: str


class Usage(TokenUsage):
    """Token counts plus how long the whole request took."""

    time_ms: int


class TranslateResponse(BaseModel):
    """Everything the results page needs."""

    role: str
    what_they_do: str
    requirements: list[CheckedRequirement]
    terms: list[ExplainedTerm]
    usage: Usage

"""checks.py: the checks we run on the model's reply. We never trust it blindly.

WHAT IS IN HERE
  strip_fences(raw)               Removes ``` fences that models sometimes wrap JSON in.
  check_shape(raw)                Parses the text and validates it against ModelOutput.
                                  Raises BadModelOutput if a field is missing or wrong.
  normalise(text)                 Lower-case and single spaces, so "Strong  Python"
                                  matches "strong python".
  check_grounding(data, advert)   Marks each requirement grounded=True only if its quote
                                  really appears in the advert. Never drops one: flags it.

HOW IT CONNECTS
  service.py calls check_shape() on the model's raw text, then check_grounding().
  Pure functions: no network, no files, no logging. tests/test_checks.py tests them directly.

SOFTWARE SKILL -> AI ENGINEERING
  Input validation, pointed at the model's output. check_shape catches a broken answer.
  check_grounding catches a confident, made-up one (a hallucination). Verify, don't
  trust: this is the core habit of an AI engineer.
"""

from pydantic import ValidationError

from Session_one.app.errors import BadModelOutput
from Session_one.app.schemas import ModelOutput


def strip_fences(raw: str) -> str:
    """Remove ``` or ```json fences that models sometimes wrap around JSON."""
    text = raw.strip()
    if not text.startswith("```"):
        return text
    lines = text.splitlines()
    lines = lines[1:]  # drop the opening ``` or ```json line
    if lines and lines[-1].strip() == "```":
        lines = lines[:-1]  # drop the closing ```
    return "\n".join(lines).strip()


def check_shape(raw: str) -> dict:
    """Parse the model's raw text and check it matches ModelOutput, or raise BadModelOutput."""
    text = strip_fences(raw)
    try:
        # Pydantic parses the JSON and checks every field and type in one step,
        # including that "type" is exactly "must" or "nice".
        output = ModelOutput.model_validate_json(text)
    except ValidationError as error:
        raise BadModelOutput(
            f"Model output failed the shape check: {error.error_count()} errors"
        ) from error
    return output.model_dump()


def normalise(text: str) -> str:
    """Lower-case the text and squash all runs of whitespace into single spaces."""
    return " ".join(text.lower().split())


def check_grounding(data: dict, advert: str) -> dict:
    """Mark each requirement grounded=True only if its quote appears in the advert.

    We never drop a requirement. If the quote is not found, we flag it instead.
    """
    advert_text = normalise(advert)
    checked = []
    for requirement in data["requirements"]:
        quote = normalise(requirement["quote"])
        # An empty quote would "match" any text, so it can never count as grounded.
        grounded = quote != "" and quote in advert_text
        checked.append({**requirement, "grounded": grounded})
    return {**data, "requirements": checked}

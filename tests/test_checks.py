"""Unit tests for check_shape and check_grounding. No network, no API key."""

import copy
import json

import pytest

from app.checks import check_grounding, check_shape
from app.errors import BadModelOutput
from tests.fakes import ADVERT, GOOD_JSON, GOOD_OUTPUT

# ---------- check_shape ----------


def test_check_shape_accepts_valid_json() -> None:
    data = check_shape(GOOD_JSON)
    assert data["role"] == "Senior AI Engineer"
    assert len(data["requirements"]) == 3


def test_check_shape_accepts_json_in_fences() -> None:
    wrapped = f"```json\n{GOOD_JSON}\n```"
    assert check_shape(wrapped) == check_shape(GOOD_JSON)


def test_check_shape_rejects_missing_field() -> None:
    broken = copy.deepcopy(GOOD_OUTPUT)
    del broken["what_they_do"]
    with pytest.raises(BadModelOutput):
        check_shape(json.dumps(broken))


def test_check_shape_rejects_bad_type() -> None:
    broken = copy.deepcopy(GOOD_OUTPUT)
    broken["requirements"][0]["type"] = "essential"
    with pytest.raises(BadModelOutput):
        check_shape(json.dumps(broken))


def test_check_shape_rejects_text_that_is_not_json() -> None:
    with pytest.raises(BadModelOutput):
        check_shape("Sure! Here is the JSON you asked for.")


# ---------- check_grounding ----------


def make_data(quote: str) -> dict:
    """Build checked data with one requirement using the given quote."""
    return {
        "role": "x",
        "what_they_do": "x",
        "requirements": [{"requirement": "x", "type": "must", "quote": quote}],
        "terms": [],
    }


def test_check_grounding_marks_real_quote_ok() -> None:
    result = check_grounding(make_data("strong Python"), ADVERT)
    assert result["requirements"][0]["grounded"] is True


def test_check_grounding_flags_invented_quote() -> None:
    result = check_grounding(make_data("10 years of Rust"), ADVERT)
    # Flagged, not dropped.
    assert len(result["requirements"]) == 1
    assert result["requirements"][0]["grounded"] is False


def test_check_grounding_ignores_case_and_extra_spaces() -> None:
    # The advert says "experience with   Kubernetes" (three spaces).
    result = check_grounding(make_data("EXPERIENCE   with kubernetes"), ADVERT)
    assert result["requirements"][0]["grounded"] is True


def test_check_grounding_flags_empty_quote() -> None:
    result = check_grounding(make_data("   "), ADVERT)
    assert result["requirements"][0]["grounded"] is False

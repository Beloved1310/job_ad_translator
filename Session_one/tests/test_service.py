"""test_service.py: the whole pipeline in service.py, run with a fake model. No network.

WHAT IS TESTED
  good JSON          -> a full result, all quotes grounded, token counts passed through.
  bad JSON           -> BadModelOutput.
  invented quote     -> the requirement is kept but flagged (grounded=False).
  model failure      -> ModelUnavailable.
  too-long advert    -> InputTooLong, before the model is even called.
  empty advert       -> EmptyAdvert.

SOFTWARE SKILL -> AI ENGINEERING
  Because the model is passed in, we can test every failure mode without calling it.
"""

import copy
import json

import pytest

from Session_one.app.config import settings
from Session_one.app.errors import BadModelOutput, EmptyAdvert, InputTooLong, ModelUnavailable
from Session_one.app.service import translate_advert
from Session_one.tests.fakes import ADVERT, GOOD_OUTPUT, FakeModel


def test_good_json_gives_a_full_result() -> None:
    result = translate_advert(ADVERT, FakeModel())
    assert result.role == "Senior AI Engineer"
    assert all(r.grounded for r in result.requirements)
    assert result.usage.input_tokens == 100
    assert result.usage.output_tokens == 50
    assert result.usage.time_ms >= 0
    assert result.terms[0].term == "RAG"
    assert result.terms[1].explanation.startswith("Not in our lookup yet")


def test_bad_json_raises_bad_model_output() -> None:
    with pytest.raises(BadModelOutput):
        translate_advert(ADVERT, FakeModel(reply="{ not json"))


def test_invented_quote_is_flagged_not_dropped() -> None:
    output = copy.deepcopy(GOOD_OUTPUT)
    output["requirements"].append(
        {"requirement": "Rust", "type": "must", "quote": "10 years of Rust"}
    )
    result = translate_advert(ADVERT, FakeModel(reply=json.dumps(output)))
    assert len(result.requirements) == 4
    assert result.requirements[-1].grounded is False


def test_model_failure_raises_model_unavailable() -> None:
    with pytest.raises(ModelUnavailable):
        translate_advert(ADVERT, FakeModel(fail=True))


def test_too_long_advert_is_rejected_before_the_model_is_called() -> None:
    too_long = "a" * (settings.max_advert_chars + 1)
    with pytest.raises(InputTooLong):
        translate_advert(too_long, FakeModel(fail=True))


def test_empty_advert_is_rejected() -> None:
    with pytest.raises(EmptyAdvert):
        translate_advert("   ", FakeModel())

"""fakes.py: a fake model and shared test data, so no test needs the network or a key.

WHAT IS IN HERE
  ADVERT        A short advert used across the tests.
  GOOD_OUTPUT   What a well-behaved model would return for ADVERT (as a dict).
  GOOD_JSON     The same thing as a JSON string.
  FakeModel     Pretends to be the model. Has the same ask_model() method as GeminiClient.
                Returns whatever reply you give it, or raises ModelUnavailable if fail=True.

HOW IT CONNECTS
  test_service.py passes FakeModel straight into translate_advert().
  test_api.py swaps it in for the real client through FastAPI's dependency override.

SOFTWARE SKILL -> AI ENGINEERING
  Test doubles. Real model calls are slow, cost money and can give a different answer
  each time, so the tests use a fake that always replies the same way.
"""

import json

from Session_one.app.errors import ModelUnavailable
from Session_one.app.schemas import TokenUsage

ADVERT = """Senior AI Engineer
We need strong Python and experience with RAG pipelines.
Nice to have: experience with   Kubernetes."""

GOOD_OUTPUT = {
    "role": "Senior AI Engineer",
    "what_they_do": "Builds Python services that feed documents to an LLM.",
    "requirements": [
        {"requirement": "Python", "type": "must", "quote": "strong Python"},
        {"requirement": "RAG", "type": "must", "quote": "experience with RAG pipelines"},
        {"requirement": "Kubernetes", "type": "nice", "quote": "experience with Kubernetes"},
    ],
    "terms": ["RAG", "quantum prompting"],
}

GOOD_JSON = json.dumps(GOOD_OUTPUT)


class FakeModel:
    """Pretends to be the model. Returns fixed text, or fails if told to."""

    def __init__(self, reply: str = GOOD_JSON, fail: bool = False) -> None:
        self.reply = reply
        self.fail = fail

    def ask_model(self, advert: str) -> tuple[str, TokenUsage]:
        """Return the fixed reply and some made-up token counts."""
        if self.fail:
            raise ModelUnavailable("fake model is down")
        return self.reply, TokenUsage(input_tokens=100, output_tokens=50)

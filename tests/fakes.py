"""A fake model and test data, so no test needs the network or an API key."""

import json

from app.errors import ModelUnavailable
from app.schemas import TokenUsage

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

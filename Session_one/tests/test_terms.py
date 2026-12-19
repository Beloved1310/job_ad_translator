"""test_terms.py: unit tests for the AI terms lookup in terms.py.

WHAT IS TESTED
  Every required term is in TERMS, hallucination uses the "200 OK with wrong data"
  comparison, lookups ignore case and understand aliases, and unknown terms get the
  "not in our lookup yet" message.
"""

from Session_one.app.terms import NOT_FOUND, TERMS, explain_term, explain_terms

REQUIRED_TERMS = [
    "LLM",
    "Prompt",
    "Tokens",
    "Context window",
    "Structured output",
    "Hallucination",
    "Evaluation",
    "RAG",
    "Embeddings",
    "Vector database",
    "Tool calling",
    "Agent",
    "MLOps",
    "Fine-tuning",
]


def test_every_required_term_is_in_the_lookup() -> None:
    for term in REQUIRED_TERMS:
        assert term in TERMS


def test_hallucination_uses_the_engineering_comparison() -> None:
    assert "200 OK with wrong data" in explain_term("hallucination")


def test_lookup_ignores_case_and_knows_aliases() -> None:
    assert explain_term("rag") == TERMS["RAG"]
    assert explain_term("Retrieval-Augmented Generation") == TERMS["RAG"]
    assert explain_term("LLMs") == TERMS["LLM"]


def test_unknown_term_gets_the_not_found_message() -> None:
    assert explain_term("quantum prompting") == NOT_FOUND


def test_explain_terms_uses_our_standard_name() -> None:
    result = explain_terms(["vector DB"])
    assert result == [{"term": "Vector database", "explanation": TERMS["Vector database"]}]


def test_explain_terms_lists_the_same_term_only_once() -> None:
    result = explain_terms(["LLM", "large language models", "RAG", "LLMs"])
    assert [t["term"] for t in result] == ["LLM", "RAG"]


def test_unknown_terms_keep_their_wording_and_are_not_repeated() -> None:
    result = explain_terms(["Quantum prompting", "quantum prompting"])
    assert result == [{"term": "Quantum prompting", "explanation": NOT_FOUND}]

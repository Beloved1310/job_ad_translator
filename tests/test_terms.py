"""Unit tests for the AI terms lookup."""

from app.terms import NOT_FOUND, TERMS, explain_term, explain_terms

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


def test_explain_terms_keeps_the_original_wording() -> None:
    result = explain_terms(["vector DB"])
    assert result == [{"term": "vector DB", "explanation": TERMS["Vector database"]}]

"""A lookup of AI terms, each explained as something a software engineer already knows.

Pure functions: no network, no files, no logging.
"""

NOT_FOUND = "Not in our lookup yet. Covered in a later session."

TERMS: dict[str, str] = {
    "LLM": "A remote function that takes text and returns likely next text. "
    "Think of it as an API that is very good at autocomplete, not a database of facts.",
    "Prompt": "The request body you send to the model. "
    "Wording, order and examples change the result, like arguments to a function.",
    "Tokens": "The unit the model reads and bills by, roughly three quarters of a word. "
    "Like bytes on a metered network connection.",
    "Context window": "The maximum request size the model accepts, measured in tokens. "
    "Like a request body size limit; anything over it is cut off or rejected.",
    "Structured output": "Asking the model to reply in a fixed JSON schema. "
    "Like an API contract, but you still validate the response.",
    "Hallucination": "A 200 OK with wrong data. "
    "The model answers confidently and fluently, but the content is made up.",
    "Evaluation": "A test suite for model behaviour. "
    "You run fixed inputs through the system and score the outputs, like regression tests.",
    "RAG": "Retrieval-augmented generation: look up relevant documents first, then paste them "
    "into the prompt. Like a cache-aside read that fills the model's context before the call.",
    "Embeddings": "A function that turns text into a list of numbers, so similar meanings "
    "end up close together. Like a hash, but similar inputs give similar outputs.",
    "Vector database": "A database indexed for 'find the nearest lists of numbers'. "
    "Like a search index, but it matches by meaning instead of exact keywords.",
    "Tool calling": "The model replies with a request to call one of your functions, "
    "with arguments. Your code runs it and sends back the result. Like an RPC the model asks for.",
    "Agent": "A loop: the model picks a tool, your code runs it, the result goes back in, repeat "
    "until done. Like a worker process whose control flow is decided at runtime.",
    "MLOps": "DevOps for models: versioning, deployment, monitoring and rollback "
    "of models and their data, the same way CI/CD handles code.",
    "Fine-tuning": "Further training an existing model on your own examples. "
    "Like forking a library and patching its defaults, instead of configuring it at call time.",
}

# Other ways adverts write the same term.
ALIASES: dict[str, str] = {
    "llms": "LLM",
    "large language model": "LLM",
    "large language models": "LLM",
    "prompts": "Prompt",
    "prompt engineering": "Prompt",
    "token": "Tokens",
    "structured outputs": "Structured output",
    "hallucinations": "Hallucination",
    "evaluations": "Evaluation",
    "evals": "Evaluation",
    "retrieval-augmented generation": "RAG",
    "retrieval augmented generation": "RAG",
    "embedding": "Embeddings",
    "vector databases": "Vector database",
    "vector db": "Vector database",
    "function calling": "Tool calling",
    "tool use": "Tool calling",
    "agents": "Agent",
    "ai agents": "Agent",
    "agentic": "Agent",
    "fine tuning": "Fine-tuning",
}


def explain_term(term: str) -> str:
    """Return the plain explanation for a term, or the 'not found' message."""
    key = term.strip().lower()
    for name, explanation in TERMS.items():
        if name.lower() == key:
            return explanation
    if key in ALIASES:
        return TERMS[ALIASES[key]]
    return NOT_FOUND


def explain_terms(terms: list[str]) -> list[dict]:
    """Attach an explanation to every term the model found."""
    explained = []
    for term in terms:
        explained.append({"term": term, "explanation": explain_term(term)})
    return explained

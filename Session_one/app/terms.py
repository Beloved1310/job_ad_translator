"""terms.py: AI terms explained as things a software engineer already knows.

WHAT IS IN HERE
  NOT_FOUND             The message for terms we have not explained yet.
  TERMS                 AI term -> explanation, written as a software engineering comparison.
  ALIASES               Other ways adverts write a term ("LLMs", "vector DB") -> the TERMS key.
  find_term(term)       Turns any spelling into our standard name ("LLMs" -> "LLM"), or None.
  explain_term(term)    Finds one term's explanation, or the NOT_FOUND message.
  explain_terms(terms)  Attaches an explanation to every term the model found, and lists
                        each term only once ("LLM" and "large language models" are one).

HOW IT CONNECTS
  service.py calls explain_terms() on the list of terms the model returned.
  Note the split: the model only *finds* the terms in the advert. The explanations
  come from this fixed table that we wrote and checked, not from the model.
  Pure functions: no network, no files, no logging.

SOFTWARE SKILL -> AI ENGINEERING
  A plain lookup table. Use the model only for what code can't do (reading messy
  text), and plain code for everything else: cheaper, faster, and the same every time.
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


def find_term(term: str) -> str | None:
    """Return our standard name for a term ("large language models" -> "LLM"), or None."""
    key = term.strip().lower()
    for name in TERMS:
        if name.lower() == key:
            return name
    if key in ALIASES:
        return ALIASES[key]
    return None


def explain_term(term: str) -> str:
    """Return the plain explanation for a term, or the 'not found' message."""
    name = find_term(term)
    if name is None:
        return NOT_FOUND
    return TERMS[name]


def explain_terms(terms: list[str]) -> list[dict]:
    """Attach an explanation to every term the model found, listing each term only once.

    The model may name the same thing twice ("LLM" and "large language models").
    Both map to one standard name, so we keep the first and skip the repeat.
    """
    explained = []
    seen = set()
    for term in terms:
        # Known terms use our standard name. Unknown terms keep the advert's wording.
        name = find_term(term) or term.strip()
        if name.lower() in seen:
            continue
        seen.add(name.lower())
        explained.append({"term": name, "explanation": explain_term(name)})
    return explained

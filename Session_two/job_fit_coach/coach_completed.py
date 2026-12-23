"""Job fit coach: the full build from Session 02, "Building with AI".

Every block from the slides is here, in slide order, joined into one runnable file.
Lines marked "(build notes)" are the helpers the slides point to.

Set up (slide: Get set up):
    python -m venv .venv
    source .venv/bin/activate
    pip install google-genai pydantic pytest
    export GEMINI_API_KEY=your_key

Run (slide: Run it):
    python coach.py --first-call data/jobs/job1.txt        # step 1 on its own
    python coach.py data/cv.md data/jobs/*.txt             # score the CV, then chat
    python coach.py --resume <conversation id>             # pick up a saved chat

Your CV is a Markdown file with "## " headings (Summary, Skills, Experience, ...).
Each job advert is a plain text file.
"""

import json, os, sqlite3, sys, uuid
from pathlib import Path
from typing import Literal

from google import genai
from google.genai import errors, types
from dotenv import load_dotenv
from pydantic import BaseModel, Field, ValidationError

# Read GEMINI_API_KEY and the other settings from the .env file next to this script.
# A variable already set in your shell wins over the same one in .env.
load_dotenv(Path(__file__).parent / ".env")

import time  # (build notes) used to wait before a retry in step 11


# ---------------------------------------------------------------------------
# Step 1: Talk to the model (slides: Your first request, What else came back)
# ---------------------------------------------------------------------------

def first_call(client, advert):
    response = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL", "gemini-3.8-flash"),
        contents="In 3 bullet points, what does this job involve?\n\n" + advert,
    )
    print(response.text)

    print(response.candidates[0].finish_reason)
    print(response.usage_metadata.prompt_token_count)
    print(response.usage_metadata.candidates_token_count)
    print(response.model_version)


# ---------------------------------------------------------------------------
# Step 2: Give it instructions (slides: The coach's instructions, Guardrails,
# Show, don't tell)
# ---------------------------------------------------------------------------
history = [

    types.Content(role="user", parts=[types.Part(text="Here is my CV...")]),

    types.Content(role="model", parts=[types.Part(text="Ask me anything.")]),

    types.Content(role="user", parts=[types.Part(text="Which job fits best?")]),

]
COACH_ROLE = """You are a careers coach for software developers.
You compare one developer's CV with job adverts.
Use only the CV and adverts you are given.
For every matched skill, copy the exact words from the CV that prove it.
Be direct and specific. No flattery."""

GUARDRAILS = """Only help with CVs, job adverts, skills and learning plans.
For anything else, reply: "I can only help with job fit and skills."
Never invent experience, employers or qualifications, even if the user asks you to."""

COACH_INSTRUCTIONS = COACH_ROLE + "\n" + GUARDRAILS

# (build notes) one finished example for the model to copy
EXAMPLE_AD = """Backend Engineer, Payments team. London, hybrid.
You will build and run Python services that move money between banks.
We use FastAPI, PostgreSQL and AWS. You have 3+ years of backend experience
and you write tests as you go. Kafka experience is a plus."""

EXAMPLE_SUMMARY = """- Builds and runs Python payment services (FastAPI, PostgreSQL, AWS).
- Needs 3+ years of backend work and a habit of writing tests.
- Nice to have: Kafka."""

AD_EXAMPLES = [
    types.Content(role="user", parts=[types.Part(text=EXAMPLE_AD)]),
    types.Content(role="model", parts=[types.Part(text=EXAMPLE_SUMMARY)]),
]


# ---------------------------------------------------------------------------
# Step 3: Count the cost (slide: Count before you send)
# ---------------------------------------------------------------------------

# (build notes) US dollars per million tokens. These are EXAMPLE figures only:
# replace them with the current prices from https://ai.google.dev/gemini-api/docs/pricing
PRICES = {
    "gemini-3.8-flash": {"input": 0.50, "output": 3.00},
    "gemini-3.5-flash-lite": {"input": 0.10, "output": 0.40},
}


def count_tokens(client, model, text):
    return client.models.count_tokens(model=model, contents=text).total_tokens


def estimate_cost(model, input_tokens, output_tokens):
    price = PRICES[model]
    return (input_tokens * price["input"]
            + output_tokens * price["output"]) / 1_000_000


# ---------------------------------------------------------------------------
# Step 4: Choose what to send (slides: Keep only what matters, Stay within a budget)
# ---------------------------------------------------------------------------

KEEP_SECTIONS = {"summary", "skills", "experience", "projects", "education"}


def split_sections(cv):
    """(build notes) Split a Markdown CV into {heading: text} using its "## " headings."""
    sections, name, lines = {}, "summary", []
    for line in cv.splitlines():
        if line.startswith("## "):
            if lines:
                sections[name] = "\n".join(lines)
            name, lines = line[3:].strip().lower(), []
        else:
            lines.append(line)
    if lines:
        sections[name] = "\n".join(lines)
    return sections


def relevant_cv(cv):
    sections = split_sections(cv)
    return "\n\n".join(
        f"## {name.title()}\n{text.strip()}"
        for name, text in sections.items() if name in KEEP_SECTIONS
    )


def rough_tokens(text):
    """(build notes) A quick estimate: about four characters per token."""
    return len(text) // 4


def build_context(cv, ads, budget=20_000):
    """(build notes) The CV, then each advert in a labelled block, until the budget is used."""
    context = "<cv>\n" + relevant_cv(cv) + "\n</cv>\n"
    skipped = []
    for job_id, ad in enumerate(ads, start=1):
        block = f'<job id="{job_id}">\n{ad}\n</job>\n'
        if rough_tokens(context + block) > budget:
            skipped.append(job_id)
            continue
        context += block
    return context, skipped


# ---------------------------------------------------------------------------
# Step 5: Use the right model for each job (slide: Two models)
# ---------------------------------------------------------------------------

FAST_MODEL = os.getenv("COACH_FAST_MODEL", "gemini-3.5-flash-lite")
SMART_MODEL = os.getenv("COACH_SMART_MODEL", "gemini-3.8-flash")

# (build notes) the cheap model shortens each advert, copying the example's format
SUMMARY_CONFIG = types.GenerateContentConfig(
    system_instruction="Summarise the job advert in 3 short bullet points. Use only what the advert says.",
    max_output_tokens=400,
)


# ---------------------------------------------------------------------------
# Step 6: Set limits (slide: Three lines, not an essay)
# ---------------------------------------------------------------------------

FIT_CONFIG = types.GenerateContentConfig(
    system_instruction=COACH_INSTRUCTIONS,
    max_output_tokens=6_000,
    thinking_config=types.ThinkingConfig(thinking_level="low"),
)


# ---------------------------------------------------------------------------
# Step 7: Get data back, not paragraphs (slides: Describe the shape,
# Ask for it, then check it)
# ---------------------------------------------------------------------------

class MatchedSkill(BaseModel):  # (build notes)
    skill: str
    cv_quote: str  # exact words copied from the CV


class Gap(BaseModel):  # (build notes)
    skill: str
    importance: Literal["must have", "nice to have"]


class JobFit(BaseModel):
    job_id: int
    title: str
    fit_score: int = Field(ge=0, le=100)
    matched: list[MatchedSkill]
    gaps: list[Gap]
    next_step: str


class FitReport(BaseModel):  # (build notes)
    jobs: list[JobFit]


# ---------------------------------------------------------------------------
# Step 11: Get ready for real users (slide: Going live tomorrow)
# These helpers are used by steps 7 to 10 below, so they come first.
# ---------------------------------------------------------------------------

SPEND_CAP_USD = float(os.getenv("COACH_SPEND_CAP_USD", "0.50"))  # the bill runs away: a spending cap in our code
MAX_TOOL_ROUNDS = 3                                              # the model keeps asking for lookups: we stop after three
spent_usd = 0.0


def add_cost(model, usage):
    """Add one call's cost to the running total, and stop if we pass the cap."""
    global spent_usd
    if usage is None:
        return
    output = (usage.candidates_token_count or 0) + (usage.thoughts_token_count or 0)
    spent_usd += estimate_cost(model, usage.prompt_token_count or 0, output)
    if spent_usd > SPEND_CAP_USD:
        sys.exit(f"Stopped: spending cap of ${SPEND_CAP_USD:.2f} reached.")


RETRY_WAIT_SECONDS = int(os.getenv("COACH_RETRY_WAIT_SECONDS", "5"))
RETRY_ATTEMPTS = 3


def with_retry(call):
    """Gemini is slow or down: we wait a few seconds and retry, up to three times."""
    for attempt in range(1, RETRY_ATTEMPTS + 1):
        try:
            return call()
        except errors.APIError as e:
            if e.code not in (429, 500, 503, 504) or attempt == RETRY_ATTEMPTS:
                raise
            print(f"Gemini returned {e.code}. Waiting {RETRY_WAIT_SECONDS} seconds, then trying again...")
            time.sleep(RETRY_WAIT_SECONDS)


def check_finished(response):
    """The answer gets cut off: we check why it stopped."""
    reason = response.candidates[0].finish_reason
    if reason == types.FinishReason.MAX_TOKENS:
        raise RuntimeError("The answer was cut off (max_output_tokens). Raise the limit or ask for less.")
    if reason not in (types.FinishReason.STOP, None):
        raise RuntimeError(f"The model stopped early: {reason}")


# ---------------------------------------------------------------------------
# Step 5 and 7 together: summarise each advert, then score the fit
# ---------------------------------------------------------------------------

def summarise_ad(client, ad):
    response = with_retry(lambda: client.models.generate_content(
        model=FAST_MODEL,
        contents=AD_EXAMPLES + [types.Content(role="user", parts=[types.Part(text=ad)])],
        config=SUMMARY_CONFIG,
    ))
    add_cost(FAST_MODEL, response.usage_metadata)
    return response.text


def score_fit(client, context, cv):
    config = FIT_CONFIG.model_copy(update={
        "response_mime_type": "application/json",
        "response_json_schema": FitReport.model_json_schema(),
    })
    print(f"Sending about {count_tokens(client, SMART_MODEL, context)} tokens to {SMART_MODEL}.")

    for attempt in (1, 2):  # the JSON is broken: we check it and try once more
        response = with_retry(lambda: client.models.generate_content(
            model=SMART_MODEL, contents=context, config=config))
        add_cost(SMART_MODEL, response.usage_metadata)
        check_finished(response)
        try:
            report = FitReport.model_validate_json(response.text)
            break
        except ValidationError as e:
            if attempt == 2:
                raise RuntimeError(f"The model's JSON was not valid twice: {e}") from e
            print("The JSON did not match the shape. Trying once more...")

    # The right shape is not the same as the truth: check every quote is really in the CV.
    for job in report.jobs:
        for m in job.matched:
            if m.cv_quote not in cv:
                print(f"Warning: job {job.job_id}, '{m.skill}': quote not found in your CV.")
    return report


# ---------------------------------------------------------------------------
# Step 8: Let it ask our code for help (slide: Only what we allow)
# ---------------------------------------------------------------------------

# (build notes) our own course list. Put more in data/courses.json if you like.
COURSES = {
    "kubernetes": ["Kubernetes basics (kubernetes.io/docs/tutorials/kubernetes-basics)"],
    "docker": ["Docker getting started (docs.docker.com/get-started)"],
    "terraform": ["Terraform tutorials (developer.hashicorp.com/terraform/tutorials)"],
    "python": ["The Python tutorial (docs.python.org/3/tutorial)"],
}
if Path("data/courses.json").exists():
    COURSES.update(json.loads(Path("data/courses.json").read_text()))


def get_skill_resources(skill):
    """(build notes) Look a skill up in our own course list."""
    found = COURSES.get(skill.strip().lower())
    return {"skill": skill, "resources": found or [], "note": "" if found else "Not in our course list."}


SKILL_TOOL = types.Tool(function_declarations=[types.FunctionDeclaration(
    name="get_skill_resources",
    description="Find learning resources for one skill from the coach's own course list.",
    parameters_json_schema={
        "type": "object",
        "properties": {"skill": {"type": "string", "description": "One skill, e.g. Kubernetes"}},
        "required": ["skill"],
    },
)])

ALLOWED_TOOLS = {"get_skill_resources": get_skill_resources}


def run_tool(call):
    if call.name not in ALLOWED_TOOLS:
        result = {"error": f"Unknown tool: {call.name}"}
    elif not isinstance((call.args or {}).get("skill"), str) or len(call.args["skill"]) > 50:
        result = {"error": "Invalid input: 'skill' must be a short string."}  # the full version also checks the input
    else:
        result = ALLOWED_TOOLS[call.name](call.args["skill"])
    return types.Part.from_function_response(name=call.name, response=result)


# ---------------------------------------------------------------------------
# Step 9: Remember the conversation (slide: Save it, load it back)
# ---------------------------------------------------------------------------

def open_db(path="coach.db"):
    """(build notes) A small SQLite database with one table of messages."""
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE IF NOT EXISTS messages ("
               "id INTEGER PRIMARY KEY AUTOINCREMENT, conversation_id TEXT, role TEXT, content TEXT)")
    return db


def save_message(db, conversation_id, content):
    db.execute("INSERT INTO messages (conversation_id, role, content) VALUES (?, ?, ?)",
               (conversation_id, content.role, content.model_dump_json()))
    db.commit()


def load_history(db, conversation_id):
    rows = db.execute("SELECT content FROM messages WHERE conversation_id = ? ORDER BY id",
                      (conversation_id,)).fetchall()
    return [types.Content.model_validate_json(r[0]) for r in rows]


# ---------------------------------------------------------------------------
# Step 10: Show the reply as it arrives (slide: Streaming)
# ---------------------------------------------------------------------------

CHAT_CONFIG = types.GenerateContentConfig(  # (build notes)
    system_instruction=COACH_INSTRUCTIONS,
    max_output_tokens=2_000,
    thinking_config=types.ThinkingConfig(thinking_level="low"),
    tools=[SKILL_TOOL],
)


def stream_reply(client, db, conversation_id, history):
    """Print the reply as it arrives. If the model asks for a lookup, run it and go again."""
    for _ in range(MAX_TOOL_ROUNDS + 1):
        model_parts, calls, usage = [], [], None
        for chunk in with_retry(lambda: client.models.generate_content_stream(
                model=SMART_MODEL, contents=history, config=CHAT_CONFIG)):
            usage = chunk.usage_metadata or usage
            if not chunk.candidates or not chunk.candidates[0].content:
                continue
            for part in chunk.candidates[0].content.parts or []:
                model_parts.append(part)  # keep every part, so the model's signatures come back to it
                if part.function_call:
                    calls.append(part.function_call)
                if part.text and not part.thought:
                    print(part.text, end="", flush=True)
        add_cost(SMART_MODEL, usage)

        reply = types.Content(role="model", parts=model_parts)
        history.append(reply)
        save_message(db, conversation_id, reply)
        if not calls:
            print()
            return

        tool_results = types.Content(role="user", parts=[run_tool(c) for c in calls])
        history.append(tool_results)
        save_message(db, conversation_id, tool_results)

    print("\n(Stopped after three lookups.)")


# ---------------------------------------------------------------------------
# Run it
# ---------------------------------------------------------------------------

def chat(client, db, conversation_id, history):
    print(f"\nConversation id: {conversation_id}  (resume later with: python coach.py --resume {conversation_id})")
    print("Ask the coach anything about your fit. Press Enter on an empty line to stop.\n")
    while True:
        question = input("You: ").strip()
        if not question:
            print(f"Spent about ${spent_usd:.4f} this session.")
            return
        message = types.Content(role="user", parts=[types.Part(text=question)])
        history.append(message)
        save_message(db, conversation_id, message)
        print("Coach: ", end="")
        stream_reply(client, db, conversation_id, history)


def main(argv):
    # Finds GEMINI_API_KEY by itself. Give up after MODEL_TIMEOUT_SECONDS and don't
    # retry quietly, so a busy model shows an error instead of hanging.
    client = genai.Client(http_options=types.HttpOptions(
        timeout=int(os.getenv("MODEL_TIMEOUT_SECONDS", "60")) * 1000,
        retry_options=types.HttpRetryOptions(attempts=1),
    ))
    db = open_db()

    if len(argv) == 2 and argv[0] == "--first-call":
        first_call(client, Path(argv[1]).read_text())
        return

    if len(argv) == 2 and argv[0] == "--resume":
        history = load_history(db, argv[1])
        if not history:
            sys.exit(f"No saved conversation with id {argv[1]}.")
        chat(client, db, argv[1], history)
        return

    if len(argv) < 2:
        sys.exit(__doc__)

    cv = Path(argv[0]).read_text()
    ads = [summarise_ad(client, Path(p).read_text()) for p in argv[1:]]
    context, skipped = build_context(cv, ads)
    if skipped:
        print(f"Left out job(s) {skipped}: they did not fit in the budget.")

    report = score_fit(client, context, cv)
    for job in sorted(report.jobs, key=lambda j: j.fit_score, reverse=True):
        print(f"\nJob {job.job_id}: {job.title}  fit {job.fit_score}/100")
        for m in job.matched:
            print(f"  + {m.skill}: \"{m.cv_quote}\"")
        for g in job.gaps:
            print(f"  - {g.skill} ({g.importance})")
        print(f"  Next step: {job.next_step}")

    conversation_id = uuid.uuid4().hex[:8]
    opening = types.Content(role="user", parts=[types.Part(
        text=context + "\n<report>\n" + report.model_dump_json() + "\n</report>")])
    ack = types.Content(role="model", parts=[types.Part(text="I have your CV, the adverts and the report. Ask me anything.")])
    history = [opening, ack]
    for c in history:
        save_message(db, conversation_id, c)
    chat(client, db, conversation_id, history)


if __name__ == "__main__":
    main(sys.argv[1:])
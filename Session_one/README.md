# Job Ad Translator

Paste an AI job advert and get back, in plain engineering language:

- **The role**, plus one sentence on what the person actually does.
- **Each requirement**, marked **must** or **nice**, with the exact quote from the advert that proves it.
- **The AI terms** in the advert, each explained as something a software engineer already knows. For example, *hallucination* is "a 200 OK with wrong data".

The app checks the model's answer before you see it. A requirement gets a green **ok** badge only if its quote really appears in the advert. If the quote can't be found, the requirement still shows, with an amber **flagged** badge. Nothing is ever silently dropped.

You can also type your own guesses in the optional **Predict first** box. After the result, the page shows which of your guesses actually appear in the advert.

Nothing is stored. There is no database.

## How to run it

You need Python 3.11 or newer and a Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey).

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env    # then put your key after GEMINI_API_KEY= in .env
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000, click **Load sample advert**, then **Translate**.

The app reads your settings from `.env` when it starts. The `.env` file is in `.gitignore`, so your key is never committed. A variable set in your shell (for example `export GEMINI_API_KEY=...`) wins over the same one in `.env`.

The app reads only `GEMINI_API_KEY`. The key stays on the server: it is never sent to the browser or written to the logs.

If the model is down, slow, or there is no key, the page shows a friendly message and a **Show saved example result** button. That button loads [samples/sample_result.json](samples/sample_result.json), which was written by hand for the sample advert. It is not a live answer, and its token counts and time are examples.

### Settings

All settings are in [app/config.py](app/config.py). They come from environment variables or the `.env` file (see [.env.example](.env.example)):

| Variable | Default | What it does |
|---|---|---|
| `GEMINI_API_KEY` | none | Your Gemini API key |
| `GEMINI_MODEL` | `gemini-3.8-flash` | Which Gemini model to use |
| `MODEL_TIMEOUT_SECONDS` | `60` | Give up on the model after this long |
| `GEMINI_THINKING_LEVEL` | `low` | How much the model thinks first: `minimal`, `low`, `medium` or `high`. Higher is slower |
| `MAX_ADVERT_CHARS` | `20000` | Reject adverts longer than this |

If the page says the model is not available and the terminal log shows `503 UNAVAILABLE` or `504 DEADLINE_EXCEEDED`, Google's servers are busy with that model. Set `GEMINI_MODEL` in `.env` to another model (for example `gemini-3.5-flash`) and restart the server.

### Shortcuts

With the `Makefile`: `make install`, `make run`, `make test`, `make lint`, `make format`.

## How to run the tests

```bash
pytest -v
```

The tests need no network and no API key. Every test that needs a model uses a fake one ([tests/fakes.py](tests/fakes.py)).

To check code style: `ruff check .` and `ruff format --check .`

GitHub Actions runs lint and tests on every push ([.github/workflows/ci.yml](.github/workflows/ci.yml)).

## How it is built

For a guided read through the code (reading order, one request start to finish, and the software skills → AI engineering map), see [CODE_TOUR.md](CODE_TOUR.md). Every file also starts with a header comment saying what it does and how it connects.

```
  Browser (static/index.html + app.js)
     │  POST /api/translate
     ▼
  main.py        route: HTTP in, HTTP out
     │
     ▼
  service.py     translate_advert(): runs the steps in order
     │
     ├──► llm.py      ask_model(): the only code that talks to Gemini
     ├──► checks.py   check_shape(), check_grounding()
     └──► terms.py    explain_terms()
```

Why each layer exists:

- **main.py (routes)** only deals with HTTP: read the request, call the service, return the response. Each named error becomes one status code and one friendly message, decided in [app/errors.py](app/errors.py).
- **service.py** runs the steps in a fixed order: validate the input, ask the model, check the shape, check the grounding, add the terms. It knows nothing about HTTP or Gemini, so it is easy to test.
- **llm.py** is the only file that knows about the model. To swap models, add retrieval or add tools, you change this file and nothing else.
- **checks.py** and **terms.py** are pure functions: text in, data out, no network and no files. They are the easiest code to test.
- **schemas.py** holds the Pydantic models. The model output is checked with them, so we never trust a reply just because we asked for a shape.
- **The model client is passed in** to the service (dependency injection). The real app passes the Gemini client; the tests pass a fake.

## The live session: the `start` branch

The `main` branch has the finished app. The `start` branch is the same app, except three functions are empty stubs for you to write live:

- `ask_model` in [app/llm.py](app/llm.py)
- `check_shape` in [app/checks.py](app/checks.py)
- `check_grounding` in [app/checks.py](app/checks.py)

To switch:

```bash
git checkout start     # the version with the stubs
git checkout main      # back to the finished version
```

On `start`, the tests for those three functions fail until you write them. That is the point: run `pytest -v` as you go and watch them turn green.

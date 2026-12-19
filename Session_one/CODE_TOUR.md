# Code tour

A guide to reading this codebase, for the session **"From Software Developer to AI Engineer"**.

The idea to land: **an AI feature is mostly ordinary software engineering.** One small step calls a model. Everything around it is validation, contracts, error handling, testing and logging: skills developers already have. What's new is the attitude to that one step: the model's answer is untrusted input, and it must be checked.

Every file starts with a header comment saying what it does, what each function does, and how it connects. This page ties them together.

## One request, start to finish

```
Browser: you click Translate
   │  static/app.js → translate()  sends POST /api/translate {"advert": "..."}
   ▼
main.py      translate()            HTTP only: read the request, call the service
   ▼
service.py   translate_advert()     runs the five steps in order:
   │
   ├─ 1. validate_advert()          empty? too long?          → EmptyAdvert / InputTooLong
   ├─ 2. llm.py  ask_model()        send advert + system prompt to Gemini, get raw text
   ├─ 3. checks.py check_shape()    is it the JSON shape we asked for?   → BadModelOutput
   ├─ 4. checks.py check_grounding() does every quote really appear in the advert?
   └─ 5. terms.py explain_terms()   attach our own plain explanations
   │
   │  logs one line: tokens in, tokens out, time
   ▼
main.py      returns JSON           (or errors.py turns any error into a friendly message)
   ▼
Browser      static/app.js → showResult()  inputs fade out, result fades in
```

## Reading order

Read in this order. Each file only depends on the ones before it.

| # | File | One line |
|---|---|---|
| 1 | [app/config.py](app/config.py) | Every setting, from `.env` |
| 2 | [app/schemas.py](app/schemas.py) | The shapes of the data: what goes in, what the model must return, what comes out |
| 3 | [app/errors.py](app/errors.py) | Named errors and the one table of friendly messages |
| 4 | [app/prompts/system.txt](app/prompts/system.txt) | The model's standing instructions (plain text, sent as-is, so it has no comments) |
| 5 | [app/llm.py](app/llm.py) | The only file that talks to Gemini |
| 6 | [app/checks.py](app/checks.py) | Never trust the reply: shape check and grounding check |
| 7 | [app/terms.py](app/terms.py) | AI terms as software comparisons. Plain code, no model |
| 8 | [app/service.py](app/service.py) | The pipeline that runs steps 1 to 5 |
| 9 | [app/main.py](app/main.py) | The HTTP route |
| 10 | [app/static/app.js](app/static/app.js) | The page's behaviour |
| 11 | [tests/fakes.py](tests/fakes.py), then the tests | How we test all of it without calling the model |

## Software skill → AI engineering

This is the skills map behind the session. Each row is something participants already know, and the part of this app where it becomes AI engineering.

| Skill you already have | Where it shows up here | What changes in AI engineering |
|---|---|---|
| API contracts, typed data | `schemas.py`, `ModelOutput` | The same contract is used twice: to tell the model what to return, and to check it did |
| Input validation | `checks.py` `check_shape()` | You validate the model's *output*, not just the user's input |
| Data integrity checks | `checks.py` `check_grounding()` | Catches hallucinations: a confident answer quoting text that isn't there |
| Wrapping an external API | `llm.py` | The model is a vendor behind an adapter. Swap it, add RAG or tools in one file |
| Writing a request body | `prompts/system.txt` | The prompt is the request body; its wording changes the result |
| Service layer, pipelines | `service.py` | An AI feature is a pipeline with one model step in it |
| Error handling | `errors.py` | New failure mode: a 200 OK with an unusable answer (`BadModelOutput`) |
| Config management | `config.py`, `.env` | Model name and thinking level are config. Changing models is a one-line change |
| Logging and metrics | `service.py` log line | Tokens are your cost metric. Log them, never the user's text |
| Dependency injection, test doubles | `service.py`, `tests/fakes.py` | Tests use a fake model: fast, free, and the same answer every time |
| Lookup tables, plain code | `terms.py` | Use the model only for what code can't do. Plain code is cheaper and always the same |
| Showing your sources | `app.js` badges and quotes | People can judge the output because they see the evidence |

## The three functions you live-code (`start` branch)

| Function | File | The concept it teaches |
|---|---|---|
| `ask_model()` | [app/llm.py](app/llm.py) | Calling a model is just an API call: a request, a response, token counts, and errors to handle |
| `check_shape()` | [app/checks.py](app/checks.py) | Structured output: ask for a schema, then validate anyway |
| `check_grounding()` | [app/checks.py](app/checks.py) | Grounding: every claim must point to evidence in the input, or it gets flagged |

Run `pytest -v` as you write each one. Its tests turn from red to green.

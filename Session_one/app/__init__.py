"""Job Ad Translator: turns an AI job advert into plain engineering language.

THE FILES, IN THE ORDER A REQUEST FLOWS THROUGH THEM
  main.py      HTTP route. Receives the advert from the browser.
  service.py   Runs the steps in order. The "pipeline".
  llm.py       Step 2: asks the model. The only file that knows about Gemini.
  checks.py    Steps 3 and 4: is the reply valid JSON? Are the quotes real?
  terms.py     Step 5: adds plain explanations of AI terms.

SUPPORTING FILES
  config.py    Settings (model name, timeout, limits, API key).
  schemas.py   The shapes of the data (Pydantic models).
  errors.py    Named errors and what the user sees for each.
  prompts/system.txt   The model's standing instructions.
  static/      The web page: index.html, app.js, style.css.
"""

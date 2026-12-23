# Job Fit Coach

Job Fit Coach compares a CV with job adverts using Google's Gemini AI.

This is a starter project for a live coding session. It runs from the start, but the steps are empty. During the session we fill them in one at a time.

---
Which job fits me best?
How do I learn Docker quickly?
## Before you start

You need two things:

1. **Python 3.11 or newer.** To check, open a terminal and run `python3 --version` (on Windows: `python --version`). If it is older than 3.11, or the command isn't found, install Python from [python.org](https://www.python.org/downloads/).
2. **A Gemini API key.** This is a password that lets the program use Gemini. Get one for free:
   1. Go to [Google AI Studio](https://aistudio.google.com/apikey) and sign in with a Google account.
   2. Click **Create API key**.
   3. Copy the key and keep it somewhere safe. You will paste it in step 5.

---

## Setup (do this once)

Type each command into your terminal and press Enter. After each step, check that you see the result described.

### Step 1: Open the project folder

```bash
cd Session_two/job_fit_coach
```

All the commands below are run from this folder.

### Step 2: Create a virtual environment

A virtual environment is a private folder for this project's packages.

| macOS / Linux | Windows |
|---|---|
| `python3 -m venv .venv` | `python -m venv .venv` |

✅ A new folder called `.venv` appears. The command prints nothing.

### Step 3: Turn on the virtual environment

| macOS / Linux | Windows |
|---|---|
| `source .venv/bin/activate` | `.venv\Scripts\activate` |

✅ Your terminal line now starts with `(.venv)`.

### Step 4: Install the packages

```bash
pip install -r requirements.txt
```

✅ The last line starts with `Successfully installed`.

This installs four packages:

- `google-genai`: talks to Gemini
- `python-dotenv`: reads your key from the `.env` file
- `pydantic`: checks the shape of Gemini's answers
- `pytest`: runs tests

### Step 5: Add your API key

First, make your own settings file by copying the example:

| macOS / Linux | Windows |
|---|---|
| `cp .env.example .env` | `copy .env.example .env` |

Then open the new `.env` file in your editor. Find this line:

```
GEMINI_API_KEY=
```

Paste your key straight after the `=`. Don't add quotes or spaces:

```
GEMINI_API_KEY=AbCdEf123...
```

Save the file.

> 🔒 **Keep your key secret.** `.env` stays on your computer: git ignores it, so it is never committed. Don't paste your key into chats or screenshots.

### Step 6: Test it

```bash
python coach.py --first-call data/jobs/job1.txt
```

✅ You see one of these:

- `Add step 1 first.` Setup works. Step 1 hasn't been added yet.
- Three bullet points about the job. Setup works, and step 1 is in place.

If you see something else, go to [If something goes wrong](#if-something-goes-wrong).

**Setup is done.** 🎉

---

## Each time you come back

Open a terminal, go to the folder and turn the virtual environment on again:

```bash
cd Session_two/job_fit_coach
source .venv/bin/activate          # Windows: .venv\Scripts\activate
```

You don't need to install anything again or re-enter your key.

---

## Running the program

| Command | What it does |
|---|---|
| `python coach.py --first-call data/jobs/job1.txt` | Step 1: asks Gemini one question about a job |
| `python coach.py data/cv.md data/jobs/*.txt` | Compares the CV with every job |
| `python coach.py --resume <conversation id>` | Carries on an earlier conversation |

If a step hasn't been added yet, its command prints a short message instead.

---

## Changing settings

All settings are in the `.env` file. Only `GEMINI_API_KEY` is required. The rest have sensible defaults.

| Setting | Default | What it does |
|---|---|---|
| `GEMINI_API_KEY` | none | Your API key (required) |
| `GEMINI_MODEL` | `gemini-3.8-flash` | The Gemini model used in step 1 |
| `COACH_FAST_MODEL` | `gemini-3.5-flash-lite` | The cheaper model used in later steps |
| `COACH_SMART_MODEL` | `gemini-3.8-flash` | The stronger model used in later steps |
| `COACH_SPEND_CAP_USD` | `0.50` | Stops the program once it has spent this many dollars |
| `MODEL_TIMEOUT_SECONDS` | `60` | How long to wait for Gemini before giving up |
| `COACH_RETRY_WAIT_SECONDS` | `5` | How long to wait before retrying when Gemini is busy (up to 3 tries) |

To change a setting, edit its line in `.env`, save the file and run the command again.

---

## If something goes wrong

| What you see | What to do |
|---|---|
| `Set GEMINI_API_KEY first` | The program can't find your key. Check that: <br>• the file is named exactly `.env` (not `.env.txt` or `env`) <br>• it is in the same folder as `coach.py` <br>• the line is `GEMINI_API_KEY=` followed by your key, with no spaces |
| `ModuleNotFoundError: No module named ...` | The virtual environment is off. Do [step 3](#step-3-turn-on-the-virtual-environment), then [step 4](#step-4-install-the-packages). |
| `command not found: python` | On macOS or Linux, use `python3` instead of `python`. |
| Nothing happens for a long time | Gemini is busy. See the next row. |
| `503 UNAVAILABLE` or `504 DEADLINE_EXCEEDED` | Gemini is busy with that model. Press **Ctrl+C** to stop. In `.env`, set `GEMINI_MODEL=gemini-3.5-flash-lite` (step 1) and `COACH_SMART_MODEL=gemini-3.5-flash-lite` (the full run), save, and run the command again. For step 1 only, `gemini-2.5-flash` also works. |
| `API key not valid` | The key is wrong or incomplete. Copy it again from [Google AI Studio](https://aistudio.google.com/apikey) and paste it into `.env`. |

---

## What's in this folder

| File | What it is |
|---|---|
| `coach.py` | The program. Each step has an empty, labelled section. |
| `requirements.txt` | The list of packages to install. |
| `.env.example` | A template for your settings. Copy it to `.env`. |
| `.env` | Your own settings and key (you create it in step 5). |
| `data/cv.md` | A sample CV. |
| `data/jobs/` | Three sample job adverts. |
| `data/courses.json` | Learning links for some skills. |
| `coach.db` | Saved conversations. Created by the later steps. |

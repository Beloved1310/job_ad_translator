# Job Fit Coach

A starter project for a live coding session. It compares a CV with job adverts using Gemini.

The project runs from the start, but the steps are empty. During the session we paste in each step's code, one at a time.

## Setup

You need Python 3.11 or newer and a Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey).

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
export GEMINI_API_KEY=...        # Windows: set GEMINI_API_KEY=...
```

## Run

```bash
python coach.py --first-call data/jobs/job1.txt     # step 1: one call to the model
python coach.py data/cv.md data/jobs/*.txt         # compare the CV with every job
python coach.py --resume <conversation id>         # carry on an earlier conversation
```

Until a step has been added, the command for it prints a short message instead.

## Files

- `coach.py`: the program. Each step has an empty, labelled section.
- `data/cv.md`: a sample CV.
- `data/jobs/`: three sample job adverts.
- `data/courses.json`: learning links for some skills.

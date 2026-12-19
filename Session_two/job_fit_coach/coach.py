"""Job Fit Coach: compares a CV with job adverts using Gemini.

This file is a starter. Each step has an empty section below.
During the session we paste each step's code into its section.

Setup:
    python -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    export GEMINI_API_KEY=...

Run:
    python coach.py --first-call data/jobs/job1.txt
    python coach.py data/cv.md data/jobs/*.txt
    python coach.py --resume <conversation id>
"""

import json
import os
import sqlite3
import sys
import time
import uuid
from pathlib import Path
from typing import Literal

from google import genai
from google.genai import errors, types
from pydantic import BaseModel, Field, ValidationError


# ============================================================
# Step 1: Talk to the model
# ============================================================
# paste step 1 code here


# ============================================================
# Step 2: Give it instructions
# ============================================================
# paste step 2 code here


# ============================================================
# Step 3: Count the cost
# ============================================================
# paste step 3 code here


# ============================================================
# Step 4: Choose what to send
# ============================================================
# paste step 4 code here


# ============================================================
# Step 5: Use the right model for each job
# ============================================================
# paste step 5 code here


# ============================================================
# Step 6: Set limits
# ============================================================
# paste step 6 code here


# ============================================================
# Step 7: Get data back, not paragraphs
# ============================================================
# paste step 7 code here


# ============================================================
# Step 11: Get ready for real users
# (This comes before steps 5 and 7 together, because they use its helpers.)
# ============================================================
# paste step 11 code here


# ============================================================
# Steps 5 and 7 together
# ============================================================
# paste step 5 and 7 code here


# ============================================================
# Step 8: Let it ask our code for help
# ============================================================
# paste step 8 code here


# ============================================================
# Step 9: Remember the conversation
# ============================================================
# paste step 9 code here


# ============================================================
# Step 10: Show the reply as it arrives
# ============================================================
# paste step 10 code here


# ============================================================
# Run it
# ============================================================

USAGE = """Usage:
    python coach.py --first-call data/jobs/job1.txt
    python coach.py data/cv.md data/jobs/*.txt
    python coach.py --resume <conversation id>"""


def main(argv):
    # No arguments: show how to run it.
    if len(argv) < 2:
        print(USAGE)
        return

    # The client reads GEMINI_API_KEY from the environment.
    if not os.environ.get("GEMINI_API_KEY"):
        print("Set GEMINI_API_KEY first: export GEMINI_API_KEY=...")
        return
    client = genai.Client()

    if argv[1] == "--first-call":
        if len(argv) < 3:
            print("Give a job file: python coach.py --first-call data/jobs/job1.txt")
            return
        # first_call only exists once step 1 has been pasted in.
        if "first_call" in globals():
            first_call(client, argv[2])  # noqa: F821
        else:
            print("Add step 1 first.")
        return

    print("This part is built in later steps.")


if __name__ == "__main__":
    main(sys.argv)

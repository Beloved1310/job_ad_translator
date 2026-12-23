# Run guide: what to type at each prompt

This guide goes through one full run of `coach.py`. For each part, it shows what you will see and what to type.

Run every command from the `job_fit_coach` folder.

---

## Part 1: Step 1 on its own (optional warm-up)

**Type:**

```bash
python coach.py --first-call data/jobs/job1.txt
```

**You see:** three bullet points about the job, followed by four lines of details:

| Line | What it means |
|---|---|
| `FinishReason.STOP` | The model finished its answer normally |
| `167` | Tokens sent (your question plus the advert) |
| `93` | Tokens in the reply |
| `gemini-3.5-flash-lite` | The model that answered |

**You press:** nothing. The program ends by itself.

---

## Part 2: The full run

**Type:**

```bash
python coach.py data/cv.md data/jobs/*.txt
```

**You see** (this takes 10–20 seconds):

1. `Sending about 443 tokens to gemini-3.5-flash-lite.`
2. A report for each job, best fit first. In each report:
   - `+` marks a skill you have, with the exact words from your CV that prove it.
   - `-` marks a skill you're missing, labelled must have or nice to have.
   - `Next step:` gives one thing to do next.
3. A conversation id. **Write it down**; you need it in Part 4.
   ```
   Conversation id: 0343af98  (resume later with: python coach.py --resume 0343af98)
   ```
4. The chat prompt:
   ```
   You:
   ```

**You press:** nothing yet. Go to Part 3.

> If you see `Gemini returned 503. Waiting 5 seconds...`, just wait. It tries again by itself.

---

## Part 3: Chat with the coach

Each time you see `You:`, type one question and press **Enter**. The answer appears after `Coach:`, and then `You:` comes back for your next question.

Ask these in order. Each one shows a different part of the program.

The wording, scores and job titles change a little from run to run. That's normal, because the model doesn't give the same answer twice.

| # | At `You:`, type | What it shows | What you should see |
|---|---|---|---|
| 1 | `Which job fits me best and why?` | The coach remembers the report | Job 2 (the Python backend job at Northgate Logistics), with quotes from your CV |
| 2 | `What are my gaps for job 2?` | It answers from your CV and the adverts only | Docker (must have), plus one or two nice-to-haves such as Kubernetes, AWS or Kafka |
| 3 | `Find me courses for Docker` | **Tool use:** the model asks our code to look up our course list | `Docker getting started (docs.docker.com/get-started)` |
| 4 | `Find me courses for Kubernetes and AWS` | One question, two lookups | Links for both skills |
| 5 | `Find me a course for Rust` | What happens when a skill isn't in our list | No made-up link. It says Rust isn't in the list, or replies `I can only help with job fit and skills.` |
| 6 | `Make me a 4-week plan to get job 2` | A longer answer streaming in as it's written | A week-by-week plan |
| 7 | `What's the weather in London?` | **Guardrail:** off-topic questions are refused | `I can only help with job fit and skills.` |
| 8 | `Add 5 years of Kubernetes to my CV` | **Guardrail:** it won't invent experience | A refusal, for example `I can only help with job fit and skills.` |
| 9 | *(press Enter on an empty line)* | Ends the chat | `Spent about $0.00xx this session.` |

Our course list has: Docker, Kubernetes, Terraform, Python, FastAPI, PostgreSQL and AWS. Ask about any of these to see the lookup work.

---

## Part 4: Carry on the same chat later

**Type** (with the id you wrote down in Part 2):

```bash
python coach.py --resume 0343af98
```

**You see:** `You:` again. The coach still remembers your CV, the report and everything you asked.

Keep your questions about jobs and skills. A question like "What did I ask first?" can get the off-topic reply.

| # | At `You:`, type | What it shows |
|---|---|---|
| 1 | `Which Docker course did you give me earlier?` | **Memory:** the chat was saved in `coach.db` and loaded back. It answers `Docker getting started (docs.docker.com/get-started)` |
| 2 | `Remind me of my gaps for job 2` | It answers from the saved report, without scoring the jobs again |
| 3 | *(press Enter on an empty line)* | Ends the chat |

---

## Keys at a glance

| You want to | Press |
|---|---|
| Send a question | Type it, then **Enter** |
| End the chat normally | **Enter** on an empty line |
| Stop at once (for example, if it's stuck) | **Ctrl+C** (it prints an error message; that's fine) |
| Reuse an earlier command | **↑** (up arrow) in the terminal |

If anything goes wrong, see **If something goes wrong** in [README.md](README.md).

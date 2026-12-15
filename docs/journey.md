# Our journey, A to Z

The story of how we built this, in plain words: what we tried, what went wrong, and what we did about it.
Status lives in PLAN.md and numbers in experiments/log.md; this file is the *why* and the *how it went*.

**How to add an entry** (every teammate's AI does this at the end of a session with real progress):
- Heading: `### YYYY-MM-DD · <Name> (<Role>) · <short title>`. Roles as in PLAN.md: English ASR, Twi ASR, Notes, Evaluation.
- A few sentences, like telling a friend: what we did, what went wrong, what we did about it, what we learned.
- Append at the bottom. Never rewrite someone else's entry.

---

### 2026-12-15 · Elise (Twi ASR) · Choosing the project
We looked at extending each of our three Prosits. After a team vote we chose option C: a clinical note for every
patient, whether they speak accented English or Twi. It builds on Prosit 3, where we measured Whisper-small on
AfriSpeech but did not finish fine-tuning or the per-accent comparison, so those became Phase 1. We started a new repo
instead of reusing the Prosit 3 one, because that repo is linked from an already graded report.

### 2026-12-15 · Perfect (English ASR) · Starting point and a two-day reset
Our starting point is the lecturer's feedback on Prosit 3: comparing Whisper-small with our own RNN on 20 clips was not
apples to apples, and Group 1 fine-tuned Whisper, which we left open. So this project asks
whether fine-tuning Whisper on Ghanaian speech helps, and whether that shows up as fewer lost or invented facts in a
clinical note. We then found that our plan was written for seven weeks, but the real deadline is the morning of 18
December. We reset PLAN.md to a day-by-day schedule, cut the extras (language detection, translate-first route,
accent-balanced training, volunteer recordings) and added a Twi fallback: if the Twi data cannot be downloaded by the
morning of the 16th, we fine-tune English only and report Twi zero-shot. We also copied the Prosit 3 feasibility notes
into evidence/; they are web-search summaries, so the Twi data licence and the LoRA-on-T4 fit are still unverified.
Lesson: write the deadline into the plan on day 1.

### 2026-12-15 · Kobina (Evaluation) · Teaching the evaluator to read "no"
We wrote the V1 scoring code: character error rate, how many drug names and doses the ASR keeps, and a note
evaluator that checks a generated note against the gold facts of each script. Before trusting the evaluator we ran
it on our own planted-error notes, and it failed in an instructive way: it never noticed when "no cough" had become
"cough", because the same words were there. We added a contradiction rule, then found it was now too eager ("return
if fever" contradicted "no fever"), so "if" clauses count as advice. It now catches 45 of the 47 planted errors and
wrongly marks 3 of 84 correct sentences. Lesson: test the measuring tool before measuring anything with it.

### 2026-12-15 · Kobina (Evaluation) · How sure were we in Prosit 3?
We built the V2 fairness table: WER per accent with confidence intervals, the gap between the best and worst accent,
and a paired test between two systems. To test it we ran it on our Prosit 3 results. It reproduced our old numbers
exactly, which was reassuring, and then showed what we never reported: on 20 clips, Whisper's 0.31 WER could easily
have been anywhere between about 0.20 and 0.46. That is why E1 needs many more clips per accent, and why every number
in this report will carry an interval.

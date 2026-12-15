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

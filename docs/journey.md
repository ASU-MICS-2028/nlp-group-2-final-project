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

### 2026-12-15 · Nana (Notes) · Picking up notes and grounding
I started on the consultation scripts, because notes, grounding and most of the evaluation all wait on them. We
already had a format for them in docs/architecture.md, so the first script (c01, a fictional malaria case) follows
it. We only added two fact types, "history" and "finding", because things like drug allergies and a temperature did
not fit. Looking around the repo, we found that some plans no longer matched the sprint: the grounding ADR still used
audio timestamps, and the test data ADR still used volunteer recordings, both of which we cut. So I proposed two
small ADRs instead of quietly working around them. The biggest open question is where audio for the
"perfect vs ASR transcript" comparison comes from now that we record nobody. c01's Twi was drafted with AI help, so a
teammate still has to read it before we trust it.
### 2026-12-15 · Opei (Evaluation) · Grounding check on the planted notes
I helped Nana with N2 while we wait for the note generator. The check reads only the transcript: does each note
sentence cite a real turn, and do its numbers, drug names and "no"/"not" agree with that turn? On our 47 planted
mistakes it catches most wrong doses, drugs and findings. What went wrong: almost a third of the true sentences
could not be checked at all, because the patient said them in Twi. Giving the checker the English translation fixed
that, which tells us the Twi side needs translation, not a cleverer checker. A trick that helped without any
translation: when the patient answers "daabi" (no) to "any fever?", we know there is no fever. We also learned
that citations alone prove little: when an invented sentence cites a plausible turn, recall drops.

### 2026-12-15 · Opei (Evaluation) · Nine more consultations and notes with planted mistakes
Most of our evaluation waits on test conversations, and only c01 existed. So we drafted nine more in c01's format:
blood pressure, diabetes, a child with diarrhoea, pneumonia, a pregnancy check-up, typhoid, a urine infection,
gastritis and asthma. Checking the doses against Ghana's Standard Treatment Guidelines caught five that were off
(for example amoxicillin is 7 days, not 5, and typhoid needs 10 to 14 days of ciprofloxacin), so we fixed them and
wrote the guideline page into each script. Kobina read every Twi line and every fact list. From the correct notes we
then made 47 notes with exactly one planted mistake each (wrong dose, wrong drug, wrong finding, a dropped "no", or a
sentence nobody said), so we can measure how many mistakes the grounding check really catches.

### 2026-12-16 · Opei (Evaluation) · Which grounding numbers to put in the report
Nana reproduced every V4 table and then asked us to be careful about which ones we quote. The citation-only check
looked good only because our planted invented sentences had no citation at all; a real model would cite something.
So the headline is the harder "stress" test, we always show the precision both ways, and we say plainly that a third
of the note cannot be checked when the patient spoke Twi, and that every negation the check misses is a Twi one.
The evidence file now prints these reading rules with the numbers, so nobody quotes the flattering row by accident.

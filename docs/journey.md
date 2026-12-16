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
### 2026-12-15 · Kobina (Evaluation) · Teaching the evaluator to read "no"
We wrote the V1 scoring code: character error rate, how many drug names and doses the ASR keeps, and a note
evaluator that checks a generated note against the gold facts of each script. Before trusting the evaluator we ran
it on our own planted-error notes, and it failed in an instructive way: it never noticed when "no cough" had become
"cough", because the same words were there. We added a contradiction rule, then found it was now too eager ("return
if fever" contradicted "no fever"), so "if" clauses count as advice. It now catches 45 of the 47 planted errors and
wrongly marks 3 of 84 correct sentences. Lesson: test the measuring tool before measuring anything with it.

### 2026-12-15 · Kobina (Evaluation) · Breaking transcripts on purpose
For the WER curve we need notes written from transcripts with 5%, 10%, 20% ... errors, but we have no audio at those
levels. So we wrote an error injector that damages the correct script turns to a chosen WER. We first wanted to copy
the error pattern of Whisper in Prosit 3, but when we looked closely most of those errors were glued words in the
dataset's references and dictated punctuation, not mishearings, so we used a simple stated mix instead and will swap
in the real mix from E2. A small surprise: the WER alignment sometimes counts two of our edits as one, so the WER came
out lower than planned; the injector now keeps adding errors until the measured WER matches. Lesson: always measure
the thing you meant to create.

### 2026-12-15 · Kobina (Evaluation) · The first point on the curve
Before any LLM note exists we could already ask: when the transcript is damaged, how many of the gold facts can a
reader still find in it? At 10% WER about one fact in four or five is already gone, and at 40% more than half. The surprise
was how many facts we could not check at all: almost half, mostly because the patient said them in Twi, which an
English word match cannot see. That is the bilingual problem in one number, and it tells us the note step and the
Twi ASR matter as much as the English WER. We also found the evaluator missed "four tablets" against "4 tablets", so
it now reads number words.

### 2026-12-15 · Opei (Evaluation) · Nine more consultations and notes with planted mistakes
Most of our evaluation waits on test conversations, and only c01 existed. So we drafted nine more in c01's format:
blood pressure, diabetes, a child with diarrhoea, pneumonia, a pregnancy check-up, typhoid, a urine infection,
gastritis and asthma. Checking the doses against Ghana's Standard Treatment Guidelines caught five that were off
(for example amoxicillin is 7 days, not 5, and typhoid needs 10 to 14 days of ciprofloxacin), so we fixed them and
wrote the guideline page into each script. Kobina read every Twi line and every fact list. From the correct notes we
then made 47 notes with exactly one planted mistake each (wrong dose, wrong drug, wrong finding, a dropped "no", or a
sentence nobody said), so we can measure how many mistakes the grounding check really catches.

### 2026-12-16 · Opei (Evaluation) · The accent gap leans high
Nana's review of the metrics pointed out a trap in our best-to-worst accent gap: we chose the best and the worst
accent on the same data we then measured, so luck alone makes the gap look bigger, most of all for accents with only
a few clips. Now every bootstrap round re-scores all the groups and picks the best and worst again, and we report how
often the same two came out on top and bottom. She also found that a note which swaps salbutamol for another drug
still "finds" the salbutamol fact; we wrote that down as the first thing to check by hand.

### 2026-12-16 · Opei (Evaluation) · Error injector keeps "38.9" in one piece
Nana's review caught a real bug: the injector lower-cased the transcript and removed all punctuation before damaging
it, so even the "perfect" 0% transcript said "38 9 degrees" with no sentence ends. Our fact checker reads 38.9 as one
number, so every point on the WER curve would have looked worse than it is. Real speech recognisers keep decimals and
full stops, so now the note generator gets the text the way a recogniser writes it, and only the WER is worked out
on the normalised words. Lesson: normalise for scoring, not for the model that reads the text.

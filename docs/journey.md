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

### 2026-12-16 · Opei (Evaluation) · A website that cannot go stale
The team agreed to build a website. We chose a plain static site that GitHub hosts for free, so it stays up while
we are being marked, and we will link a live demo once the pipeline runs end to end. The rule we set: the site never
holds a typed number. A small script reads our evidence files and writes the data the pages show, so when a result
changes, the site changes with it. Results we do not have yet say "not measured yet" instead of a placeholder number.

### 2026-12-15 · Opei (Evaluation) · A list of the words that matter most
Word error rate counts every word the same, but in a clinic a wrong drug name is far worse than a wrong "the". So we
want a second score: how many medical words the speech model gets right. For that the code needs a list of which words
are medical. There was no ready list, so we built one: the drugs and conditions from our first script, the rare,
clinical-looking words in all 5,051 clinical sentences of AfriSpeech's dev and test splits, and common Ghanaian drugs
and conditions. The mined words had a lot of junk (typos, words glued together, general biology words), which we took
out by hand. We first read only part of the test split, then went back and read all of it, so whatever test clips we
pick are covered. We left the train split out on purpose, because test clips must never come from training data.

### 2026-12-15 · Kobina (Evaluation) · Breaking transcripts on purpose
For the WER curve we need notes written from transcripts with 5%, 10%, 20% ... errors, but we have no audio at those
levels. So we wrote an error injector that damages the correct script turns to a chosen WER. We first wanted to copy
the error pattern of Whisper in Prosit 3, but when we looked closely most of those errors were glued words in the
dataset's references and dictated punctuation, not mishearings, so we used a simple stated mix instead and will swap
in the real mix from E2. A small surprise: the WER alignment sometimes counts two of our edits as one, so the WER came
out lower than planned; the injector now keeps adding errors until the measured WER matches. Lesson: always measure
the thing you meant to create.

### 2026-12-15 · Opei (Evaluation) · Grounding check on the planted notes
I helped Nana with N2 while we wait for the note generator. The check reads only the transcript: does each note
sentence cite a real turn, and do its numbers, drug names and "no"/"not" agree with that turn? On our 47 planted
mistakes it catches most wrong doses, drugs and findings. What went wrong: almost a third of the true sentences
could not be checked at all, because the patient said them in Twi. Giving the checker the English translation fixed
that, which tells us the Twi side needs translation, not a cleverer checker. A trick that helped without any
translation: when the patient answers "daabi" (no) to "any fever?", we know there is no fever. We also learned
that citations alone prove little: when an invented sentence cites a plausible turn, recall drops.

### 2026-12-15 · Opei (Evaluation) · Note generator code, before the model choice
I helped Nana get N1 ready so that the moment ADR-3 names a model, notes can be written. The generator asks for an
English SOAP note where every sentence names the transcript turns it came from, which is what the grounding check
needs. We kept the model behind one small function so changing models changes nothing else. What we have not done:
call a real model. The tests use a fake one, so we still do not know how well any model follows the format.

### 2026-12-15 · Opei (Evaluation) · Nine more consultations and notes with planted mistakes
Most of our evaluation waits on test conversations, and only c01 existed. So we drafted nine more in c01's format:
blood pressure, diabetes, a child with diarrhoea, pneumonia, a pregnancy check-up, typhoid, a urine infection,
gastritis and asthma. Checking the doses against Ghana's Standard Treatment Guidelines caught five that were off
(for example amoxicillin is 7 days, not 5, and typhoid needs 10 to 14 days of ciprofloxacin), so we fixed them and
wrote the guideline page into each script. Kobina read every Twi line and every fact list. From the correct notes we
then made 47 notes with exactly one planted mistake each (wrong dose, wrong drug, wrong finding, a dropped "no", or a
sentence nobody said), so we can measure how many mistakes the grounding check really catches.

### 2026-12-16 · Opei (Evaluation) · From one page to a project website
Kobina wanted a full website the lecturer can open any time, so the one-page results site became five pages: a home
page with three headline numbers, how the pipeline works, an explorer with all ten consultations and every checked
note, the results charts, and a page on data, ethics and the team. The explorer is computed in advance, so it never
depends on a model being awake or a quota being left. We kept the rule that no number on the site is typed by hand.

### 2026-12-16 · Opei (Evaluation) · Error injector keeps "38.9" in one piece
Nana's review caught a real bug: the injector lower-cased the transcript and removed all punctuation before damaging
it, so even the "perfect" 0% transcript said "38 9 degrees" with no sentence ends. Our fact checker reads 38.9 as one
number, so every point on the WER curve would have looked worse than it is. Real speech recognisers keep decimals and
full stops, so now the note generator gets the text the way a recogniser writes it, and only the WER is worked out
on the normalised words. Lesson: normalise for scoring, not for the model that reads the text.

### 2026-12-16 · Opei (Evaluation) · Which grounding numbers to put in the report
Nana reproduced every V4 table and then asked us to be careful about which ones we quote. The citation-only check
looked good only because our planted invented sentences had no citation at all; a real model would cite something.
So the headline is the harder "stress" test, we always show the precision both ways, and we say plainly that a third
of the note cannot be checked when the patient spoke Twi, and that every negation the check misses is a Twi one.
The evidence file now prints these reading rules with the numbers, so nobody quotes the flattering row by accident.

### 2026-12-16 · Opei (Evaluation) · Making the note generator safe to run
Nana reviewed the note generator before its first real run and found two things that would have spoiled it. The
prompt told the model to keep numbers "exactly as said", so a perfect note could say "four tablets" while our gold
fact and checker look for "4". Worse, if Gemini's safety filter blocked one consultation (symptoms and drugs can
trigger it), the whole batch would have crashed. Now numbers are asked for as digits, and a blocked, empty or
timed-out answer becomes one failed note that we count, while the rest of the batch carries on.

### 2026-12-16 · Opei (Evaluation) · From a website to a web app
Kobina asked for a live page with a backend rather than a static site, so the marker can actually try the system.
The pages moved into `web/`, and a small FastAPI backend now runs our own code: the error injector damages a
transcript to the chosen error rate, the note generator asks Gemini for a note, and the grounding check judges
every sentence. A visitor can also edit a sentence and check it again. The first test surprised us: changing a
dose did not raise a flag, because that sentence cited a turn that is partly Twi, and the checker rightly said it
could not read it. We kept that behaviour and changed the page text to point people at English-cited sentences.
We picked Vercel's free plan because it runs Python and stays on; the deploy itself still has to be done with
Kobina's account, and the real Gemini call waits for the model choice.

### 2026-12-16 · Opei (Evaluation) · Making the site look like ours
Kobina shared a design kit whose point is that AI-built sites all look the same. We went through our pages with
its checklist and found most of the tells: small labels over headings, rows joined with dots, coloured side bars
on every note sentence, identical boxes. We replaced them with plain type and space, picked fonts made by SIL for
African-language readers (the first font we tried could not draw the Twi letters ɛ and ɔ), and kept one visual
idea from the project itself: a wavy proofreading line under any sentence the checker flags.

### 2026-12-16 · Opei (Evaluation) · A record button, and saying whose ears it uses
Looking at the web page, Kobina asked the obvious question: where do you speak? The page only started from our
written scripts. We added a Record button, but our own Whisper is far too big for a free website, so the speech is
written out by Gemini, the same service that writes the note. We made the page say that plainly, because a visitor
could easily think they were testing our fine-tuned model, and we added a warning not to record real patients,
since the audio goes to Google.

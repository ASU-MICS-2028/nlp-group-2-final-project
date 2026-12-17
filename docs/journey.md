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

### 2026-12-15 · Kobina (Evaluation) · A day-by-day sprint plan
I asked Claude to turn our reset PLAN.md and the five additions we agreed on (modality comparison, WER curve,
grounding baselines, per-accent results, ablations) into one step-by-step plan with owners and the rubric item each
step feeds. The first version lived only in a shared doc and drifted from the repo within hours (it still listed the
scripts as not started), so we moved it into docs/sprint-plan.md and took all status out of it: status stays in
PLAN.md. We also wrote down that anyone can work on anyone's task, because two days is too short to wait for one
person. Lesson: a plan outside the repo goes stale fast.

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

### 2026-12-15 · Kobina (Evaluation) · A first ethics draft that waits for our numbers
We drafted the ethical analysis early, so that it argues from our own measurements instead of general worries: the
accent gap, how many facts survive transcription errors, how many invented sentences the check catches. Where a
number does not exist yet the draft has a slot that names the evidence file it must come from. Every outside claim
(the 0.35 vs 0.19 WER gap, Whisper inventing text in about 1% of transcriptions, clinicians following wrong advice
more often) was checked against the paper before it went in.

### 2026-12-15 · Kobina (Evaluation) · How sure were we in Prosit 3?
We built the V2 fairness table: WER per accent with confidence intervals, the gap between the best and worst accent,
and a paired test between two systems. To test it we ran it on our Prosit 3 results. It reproduced our old numbers
exactly, which was reassuring, and then showed what we never reported: on 20 clips, Whisper's 0.31 WER could easily
have been anywhere between about 0.20 and 0.46. That is why E1 needs many more clips per accent, and why every number
in this report will carry an interval.

### 2026-12-15 · Kobina (Evaluation) · The first point on the curve
Before any LLM note exists we could already ask: when the transcript is damaged, how many of the gold facts can a
reader still find in it? At 10% WER about one fact in four or five is already gone, and at 40% more than half. The surprise
was how many facts we could not check at all: almost half, mostly because the patient said them in Twi, which an
English word match cannot see. That is the bilingual problem in one number, and it tells us the note step and the
Twi ASR matter as much as the English WER. We also found the evaluator missed "four tablets" against "4 tablets", so
it now reads number words.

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

### 2026-12-16 · Perfect (English ASR) · A wider test set and our first fine-tune
We built a 205-clip test set with three accents we promised never to train on, ran Whisper-small on it, then fine-tuned
it on 360 clips. The first training attempt was far too slow (minutes per step), so we put LoRA in the decoder only;
even then the laptop ran out of memory and swapped. Overall error went down and the accents we trained on improved, but
a held-out swahili clip made the fine-tuned model repeat one word until it ran out, which turned the held-out average
from better into worse. We report both, and keep the bad clip in the headline number (evidence/e3-compare.txt).
Lesson: look at individual transcripts before trusting an average.

### 2026-12-16 · Opei (Evaluation) · A wider English test set (E1)
I helped Perfect with E1 so the zero-shot run can start. Our sandbox cannot download the AfriSpeech parquet files,
so we read the text columns through Hugging Face's dataset viewer API instead, 100 rows at a time; the train split
took three tries and one row never came back. The surprise: the train split already has almost a thousand Twi
clinical clips, so after fine-tuning, our Ghana row is a seen accent. The real held-out test is 36 other accents.
We also saw how few speakers some accents have, which means our confidence intervals must resample speakers.

### 2026-12-16 · Opei (Evaluation) · The accent gap leans high
Nana's review of the metrics pointed out a trap in our best-to-worst accent gap: we chose the best and the worst
accent on the same data we then measured, so luck alone makes the gap look bigger, most of all for accents with only
a few clips. Now every bootstrap round re-scores all the groups and picks the best and worst again, and we report how
often the same two came out on top and bottom. She also found that a note which swaps salbutamol for another drug
still "finds" the salbutamol fact; we wrote that down as the first thing to check by hand.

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

### 2026-12-16 · Opei (Evaluation) · Ethics draft waits for its own numbers
Nana checked every number in the ethics draft. Two of them came from the X3 run, which we had to redo after she found
the decimal bug, so they are now marked slots until the X3 PR is merged. She also pointed out that our own grounding
results are an ethics finding: the check is weakest for patients who speak Twi. That now has its own slot, the
safety paragraph uses the harder stress-test numbers, and our opinion about invented sentences is marked as an argument.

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

### 2026-12-16 · Opei (Evaluation) · Invented sentences now sit where they belong
Nana's review of the planted notes noticed that every invented sentence was added at the end of the plan, even ones
like "No known drug allergies." that belong in the history. A checker could learn "an extra plan sentence is
suspicious" instead of checking what the sentence says. Each one now goes into its own SOAP section. Only the
position and section of 8 of the 47 planted notes changed; every other sentence is the same. This makes the
grounding check's hard "stress" test harder: a fake citation now points at the history turns, which are often Twi.

### 2026-12-16 · Opei (Evaluation) · No recordings after all
We had planned to read a few of our scripts aloud so the speech recogniser would make real mistakes on them, but in
a three-day sprint that meant consent notes, audio storage and recording time. We chose instead to damage the perfect
transcripts on purpose (the error injector we already have) and to read the result at the error rates our systems
really reach on real audio: AfriSpeech clinical clips for English and UGSpeechData Akan for Twi. What we lose is real
mixed English-and-Twi conversation audio, and we will say so in the report. A small follow-up: the injector needs
separate error rates for English and Twi turns.

### 2026-12-17 · Nana (Notes) · Picking the note model, and reviewing as a team
Yesterday I reviewed most of Opei's pull requests. Re-running his numbers myself caught real problems before they
reached the report: the "perfect" transcripts in the error curve had split "38.9" into "38 9", the grounding check
looked clever only because our planted invented sentences had no citation, and the web app let anyone use our
Gemini key. Opei fixed each one quickly. I also learned to slow down: I first approved PRs faster than I could
explain them, so now each review gets a plain-words brief before I decide. Today the blocker was the note model.
Google's model list had changed a lot (gemini-2.5-flash is now silently routed to another model), so we read the
official pages and proposed gemini-4-hydrogen with the stable gemini-3.8-flash as fallback, one model for every run.

### 2026-12-15 · Elise (Twi ASR) · Reviewing and merging the sprint reset
We reviewed Perfect's sprint-reset PR with the AI before merging it. The new day-by-day plan was sound, but cutting
tasks had left loose ends: T3 was listed both as "never cut" and as dropped by the Twi fallback, some tasks still
depended on the cut recordings (T4), N2 still mentioned timestamps although E5 was cut, and the copied evidence file
used Prosit 3 task names. We posted the review on the PR, fixed those points in one extra commit and merged it. The
open question about which audio I1 and V3 use was later answered by ADR-9 (no recordings, injected errors). Lesson:
when you cut a task, check every row that depends on it.

### 2026-12-17 · Elise (Twi ASR) · The Akan zip that would not open
The Twi data downloaded fine and its checksum matched, but `unzip` silently skipped about 2,700 clips and the Mac
tools stopped early, because the zip's table of contents points to the wrong places. We wrote a small extractor that
walks the file and keeps a clip only if its checksum matches, which recovered all but 26 clips. Then we split the clips
into train and test by speaker, so no voice is in both. The scripts and the run log had sat on one laptop overnight
without being committed; they are now in a PR. Lesson: "tested on 2 files" is not "tested", and commit the code that
made the evidence on the same day.

### 2026-12-17 · Opei (Evaluation) · The first real notes
With Nana's model choice and a key we finally ran the note writer for real: 10 notes from clean transcripts and 180
from transcripts we damaged on purpose. Before the big run we tried two scripts on both models, as Nana's decision
asked, and both read the Twi correctly. The notes lose facts as the transcripts get worse, as we expected. What
surprised us is our own evaluator: it calls a third of the sentences in perfect notes "unsupported", because the
model writes true advice that is not on our list of key facts. So we will not report that number as invented
content until a person has checked a sample.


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
Nana checked every number in the ethics draft. Two of them came from the X3 run, which we had to redo after he found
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

### 2026-12-16 · Opei (Evaluation) · The error mix we guessed was wrong
Perfect's Whisper results gave us real transcripts, so we stopped guessing how speech recognition goes wrong and
measured it. Our Whisper hardly ever drops a word; it mostly swaps or adds words, and many of the added ones are
spoken punctuation like "full stop". With the real mix more facts survive the same error rate than our guess said,
and at the error rate our models really reach, a bit over half of the facts we can check are still in the transcript.
The fine-tuned model is not clearly better here: the intervals overlap, so we say so instead of claiming a win.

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

### 2026-12-17 · Perfect (English ASR) · The fair test said something less flattering
We rescored both models on Opei's bigger test set (640 clips, 36 accents the model had never heard in training). The
earlier 205-clip result looked good, but on the fair set the fine-tuned model is slightly worse overall (0.4340 to
0.4490). It is clearly better on the accents we trained on (0.3726 to 0.2838) and worse on the unseen ones, mostly
because a few clips make it repeat a word dozens of times. Most unseen accents still improved, so the average hides a
messier story. We also lost time because the dataset website rate-limited us, so we read the files directly, and
because a merge script of ours overwrote two PLAN cells that we then restored. Lesson: pull before you build, and
believe the larger test set.

### 2026-12-17 · Perfect (English ASR) · Reviewing and merging 14 PRs, and what went wrong doing it
Written in detail on purpose, because the report's contribution and limitations sections will need it.

**How it started.** We found out late that two versions of E1 existed. I had built a 205-clip test set from the
dev split (PR #22). Opei, helping me, had built a 640-clip one from the test split (PR #16) at the same time, and
neither of us had pulled before starting. #16's set is better: its 36 held-out accents have no clips at all in the
training split (mine were three accents I only promised not to train on), and it caps clips per speaker. We kept
#16 as E1 and kept my 205-clip run as a pilot. Lesson, said to me more than once: pull and check open PRs before
building anything.

**Reviewing the PRs.** For each PR I merged it with the current main in a scratch copy and ran the whole test suite
before approving, and I read the code rather than trusting the green tests. What I found:
- #5 (medical term list): fine. The list was mined partly from the test split's text, so it is a scoring list, not an
  independent one, and the report must say so.
- #12 (fairness tool): fine, but its confidence intervals resample clips, not speakers. Some accents have one speaker,
  so the intervals will be too narrow.
- #16 (E1): no bugs, but its manifest had no audio files and the download path was untested.
- #13 and #17: sound. #13 is honest that 57 of 124 facts cannot be checked by string matching, mostly Twi.
- #18 (web app): Nana had asked for two fixes (the note endpoint was an open proxy to our Gemini key, and the privacy
  wording). Both were in. Two leftovers: the recording endpoint still accepts any audio, which can use up our free
  quota (slowed only by rate limits), and the recorded audio goes to Google. The web app's ADR was numbered ADR-10,
  the same as mine, so I renumbered it ADR-11.

**What went wrong while merging.**
1. The dataset website rate-limited our audio download (HTTP 429). We read the parquet files directly instead and
   checked the fingerprint (736a43bc49a91110), so it is provably the same 640 clips.
2. My first training run took about 165 seconds per step; putting LoRA in the decoder only made a step about 2 seconds.
   Later the laptop ran out of memory and swapped, and a "5 minute" job took 51 minutes. I should not have promised 5.
3. I resolved the merge conflicts with a script that picked whole PLAN rows. It overwrote #14's V4 status and #20's
   V3 wording. I only found that because I wrote a second script to compare every changed PLAN cell against the final
   file; it was restored in PR #23. Two learnings sections had also been duplicated; no unique line was lost.
4. #18 merged while GitHub still showed Nana's "changes requested", because he never re-reviewed after the fix.

**The result that matters.** On the fair 640-clip set, zero-shot WER is 0.4340 and fine-tuned 0.4490: slightly worse
overall. It is clearly better on accents we trained on (0.3726 to 0.2838) and worse on unseen accents (0.5154 to
0.6263), mostly because of a few clips that repeat one word dozens of times (1,043 inserted words in 8 loop clips,
against 371 in 12 for zero-shot). 26 of the 36 unseen accents did improve, but most have only 5 clips from one speaker.
The 205-clip pilot had looked much better (0.3141 to 0.2783), which shows how much the test set matters.

**Open problem found after pulling.** Opei's PR #24 re-ran X3 (fact survival against WER) with the error mix and WER
anchors taken from my pilot: 0.31 for zero-shot and 0.28 for fine-tuned. On the 640-clip set they are 0.43 and 0.45,
and fine-tuning is not an improvement. If #24 merges as is, the ethics section will quote 0.28 for our system while
the results section says 0.45. X3 needs re-running with the 640-clip transcripts before the numbers go in the report.

### 2026-12-17 · Perfect (English ASR) · A second round of PR reviews, and a number that would have contradicted itself
Pulled again after Elise, Opei and Nana opened seven more PRs (#24 to #30). None of them conflicted with main, so the
risk this time was in the content, not the merge.

**What I read and what I decided.**
- #25 (Nana, ADR-12): proposes `gemini-4-hydrogen` for the note generator, `gemini-3.8-flash` as fallback. It is only a
  proposal and leaves the unknowns (free-tier limits, the quick test result, the final model id) marked TBD. It also
  says plainly why sending notes to Google's free tier is acceptable: every script is fictional. I cannot check the
  model names myself; they are Nana's reading of Google's pages. Merged.
- #26 (Elise, Akan extractor): the UGSpeechData zip has about 1.96 GB of extra bytes, so `unzip` skipped 2,731 of
  18,787 clips and Python's zipfile refuses to open it. The extractor walks the file, looks each file up by name, and
  keeps it only if its size and CRC match. It also refuses paths that would write outside the output folder, and the
  train/test split is by speaker. Merged.
- #28, #29, #30 (Elise, report drafts and a repo check): honest drafts. Unread sources are marked *(check)* and each is
  labelled "checked by: nobody yet". The repo check found that branch protection on main is off. One flag for the
  integrator: #28's "Hausa 0.43 against Setswana 0.23" is from my 205-clip pilot, not the 640-clip set. Merged.
- #27 (Elise, Twi baselines) is a draft with its runs still going, so I left it.
- #24 (Opei, X3 with the measured error mix) I did **not** merge. Its WER anchors (0.31 and 0.28) come from my pilot.
  On the fair set they are 0.43 and 0.45, and fine-tuning is not an improvement, so the ethics section would quote
  a number the results section contradicts. It needs a re-run with the 640-clip transcripts.

**A mistake I nearly repeated.** Last time my conflict script overwrote two PLAN cells. This time, before saying it was
fine, I compared every PLAN cell each PR changed against the final file. Nothing was lost.

**What is still open.** My own 640-clip results are pushed on branch `english-e2-e3-640` but are not on main yet, and
#24 depends on them.

### 2026-12-17 · Opei (Evaluation) · Notes again, on the fair error rates
Our first 180 notes used transcripts damaged to the pilot error rates. Once Perfect's 640-clip results were in, we
wrote 210 new notes at the real rates (0.43 and 0.45) and the measured error mix. Notes still keep about 63% of the
facts at those rates. The fine-tuned model is no better here, so the report compares error rates, not the two models.

### 2026-12-17 · Opei (Evaluation) · Anchoring on the fair test set
Perfect re-scored both English models on the full 640-clip test set, and the numbers changed a lot: 0.43 for plain
Whisper and 0.45 for our fine-tuned one, instead of 0.31 and 0.28 on the pilot. So we re-did the facts-vs-errors run
at the new error rates and with the new error mix. Fewer than half of the facts we can check survive at those rates.
Fine-tuning is not better overall on the fair set, so we no longer compare the two models on facts kept.

### 2026-12-17 · Opei (Evaluation) · Fairer for us, less fair for others
With Perfect's 640-clip results we built the fairness table. We changed the intervals to re-draw whole speakers,
because several clips from one person are not independent evidence. The table shows something we did not expect:
fine-tuning made Whisper clearly better for Ghanaian speakers, our target users, but worse for accents it never
trained on, so the gap between the best and worst group got wider. That goes into the ethics section.


### 2026-12-17 · Perfect (English ASR) · Checking Opei's re-anchoring, and a review I got wrong
Written in detail because the report's honesty depends on these checks, and because I was reminded that the journey entry
is part of the job, not an extra. I had finished the #24 and #31 work before writing it, which is the wrong order.

**What I did.**
- #24 (Opei, X3 fact survival) had been rebuilt on my 640-clip results. I did not take its word for it. I checked the two
  anchors against my own summary files (0.4340 and 0.4490, so the levels 0.43 and 0.45). The error mix was harder to
  check: its S/D/I shares (0.562 / 0.067 / 0.371) differ from the raw totals in my run summaries (0.51 / 0.06 / 0.43).
  I recomputed it with the PR's own `mix_from_csv` and got exactly Opei's numbers. The gap is deliberate: the function
  leaves out spoken punctuation such as "full stop" and "comma" that Whisper writes out from dictated clips. 300 tests
  passed and I merged it.
- #31 (Opei, 220 real Gemini notes): I looked at the key risks first (no API key or token pattern anywhere in the 220
  committed notes), then reproduced the main table. I rebuilt the damaged transcripts with the error-injector commands
  written at the top of the X3 evidence file, re-scored the committed notes with `run_llm_notes`, and diffed the result
  against the committed table. They were identical, so every number in that table can be traced from files in the repo.
  303 tests passed and I merged it.

**What I got wrong.** I told you #31 was still built on my 205-clip pilot numbers and was about to ask you to choose
between merging it as it was or regenerating notes with the team's Gemini key. That was wrong. I had read the
PR's description and file list but not its newest commits. Opei had already re-anchored the notes on the 640-clip
results (levels 0.43 and 0.45, with the right error mixes), kept the old notes in a `pilot-mix` folder, and merged #24
into the branch. Nothing needed regenerating. The cost of my mistake was a pause and a question that should not have been
asked. The fix for me is simple: before judging a PR, read its latest commits and run it, not only its description.

**What the numbers say.** With the damaged transcripts at our models' real WERs, fact recall in the notes falls from
0.7581 (clean) to 0.6317 at 0.43 and 0.6156 at 0.45; the intervals overlap, so the report cannot say the fine-tuned
model keeps more facts. The evaluator calls about 35% of sentences "unsupported" even on clean notes, because true advice
such as "drink plenty of water" is not on the gold-fact list. So we do not claim an invented-content rate. The 20-sentence
check of those notes was done by an AI at Kobina's request, so it is not the human hand check the plan asks for, and the
report must say that.

**What is still open.** #27 (Elise's Twi baselines) is a draft with its runs not finished. Hugging Face upload of the E3
model is still not done, since it needs your login. I have not checked whether the V2 fairness tool has been run on the 640-clip results; if not, that is the most useful
thing left for the report.

### 2026-12-17 · Perfect (English ASR) · Report 3.3, a fairness table that changed the story, and the model goes online
With the deadline close, we turned my results into report text and closed the open E3 item.

**Report section 3.3.** I wrote the English ASR section from the 640-clip files only (`evidence/e2-640-*`,
`e3-640-*`), with a results table, the repetition-loop explanation and a limits paragraph, plus my line in section 5.
I had committed it before you told me to. You corrected me ("never commit unless i tell you to"), I undid the commit
(soft reset, nothing lost) and waited. The lesson: finish the edits, report them, and wait for the word.

**The fairness table (V2) on the 640 clips.** Running Opei's tool on my two CSVs gave something the plain WER table
hides: the overall change from fine-tuning, +0.0149, has a 95% interval of [-0.0883, +0.1270] and p = 0.794, so we
cannot say the fine-tune made the whole set worse or better. It shows clear gains in the accents we trained on
(twi, hausa, yoruba) and in swahili and the akan groups. The same run let me re-count the held-out accents, which I
had only quoted from memory: 26 of 36 improved, 10 got worse, which matches. I added the interval to section 3.3
and saved the table as `evidence/v2-fairness-640.md`. Its intervals resample clips, not speakers, so they are too
narrow, and the file header says so. My first run of the tool had an empty held-out list (my script looked for the
accent table in the wrong file; it lives in `e3-640-loops.txt`), so I deleted that output and re-ran it properly.

**Putting the model on Hugging Face.** E3's done-when says "model on Hugging Face". `hf` was not found in your
terminal because it only exists in the project's `.venv`; running `.venv/bin/hf` fixed that. You made the token and
logged in yourself (it never passed through the chat), and chose public so teammates and graders can open it. A
first `hf repo create` call failed because that command name has changed; `hf upload` created the repo anyway. I
checked from outside the login that the repo is public with all 8 files. I did not download it back and run it. The
model card says research prototype, not for clinical use, non-commercial (AfriSpeech-200 is CC BY-NC-SA 4.0, our
reading, not legal advice), and that the fine-tune did not beat zero-shot overall.

**What I learned.** The honest headline of E3 is "no overall change we can prove, better on what we trained on".
A single WER and an interval say different things, and the interval is the one to put in the report.

**Still open on my side:** re-check #27 when Elise's runs are finished. I did not test loading the uploaded model.

### 2026-12-17 · Perfect (English ASR) · Covering Elise on Twi, and a limitations section
Elise has not been reachable since the morning and her T2 pull request (#27) has had no push since 06:33, with the
deadline the next morning. We decided not to wait for her. This is the plan and what happened so far, written before
the Twi numbers exist, so nothing here claims a Twi result.

**What we did.** I took the cover role the plan gives me as Elise's backup. I wrote a dated cover note in PLAN
("Perfect covering Elise") so she would not start the same run again. I copied her MMS model code and its tests from #27
onto my own branch `t2-twi-covering-elise` (her 4 tests pass, and the whole suite is 307 passed, 8 skipped), and
downloaded the MMS-1b-all weights plus the Akan (`aka`) adapter. I also wrote report section 3.7 (Limitations) from
our own evidence files, with a placeholder bullet for Twi that must be filled or replaced by a plain "not measured".

**What went wrong.**
- My first model download died after 2 MB. I had started it with `&` inside a shell that then exited, and the tool told
  me "completed", which only meant the shell had finished. I checked the folder size and found it empty, and re-ran
  it with the tool's own background mode. It completed (3.86 GB).
- I also misread `du` on the Hugging Face cache, because the files are stored behind shortcuts, so a folder showing
  2.1 MB held the whole model. Listing the files showed the real sizes.
- My own plan sounded too sure: I wrote "about 12 GB" of disk without checking. You then said you had no space for the
  7.66 GB audio file. The disk showed 16 GB free before the model download and 12 GB after, so it fits, tightly, if
  the zip is deleted after extracting only the 500 test clips. You chose not to download it yet.

**What it means.** The Twi audio (UGSpeechData `Akan.zip`, 7.66 GB) lives only on Elise's laptop, so T2 cannot run
until someone downloads it. Until then Twi has no measured WER. If it never gets done, the report must say so, and
only the 116 Ghana clips we already have can be used for anything Twi-related, as Twi-accented English, never as Twi
speech.

**What I learned.** A background job saying "completed" is not the same as the job having worked, and an estimate of
disk or time needs a measurement next to it.

**Still open:** the Twi audio download, running MMS-1b-all (Akan) and Whisper-small on the 500-clip test set, deciding
T3 (cut under the Twi fallback), and writing 3.4. I did not run the code on real Twi audio.

### 2026-12-17 · Nana (Notes) · Getting the website live on Vercel
I deployed the web app to my own Vercel account. The first build failed because the Root Directory was the repo root, so Vercel could not find the app. After I set it, the next build failed on a `vercel.json` setting for `app.py` that Vercel did not accept, so we removed that file. The free plan's default time limit is already longer than the one it asked for. I then moved the app from `web/app.py` to `app/main.py` and finished the move so nothing broke: the tests, the copy script, the site data path, and a `.gitignore` exception that would have quietly left the site's data files out. I also found that Git had changed the line endings of three files, which would have failed a byte-for-byte test on my teammates' Macs. The site is live at https://nlp-group-2-final-project.vercel.app/. A curl check showed the pages, the grounding check and the error injector all work, and one real note for c01 came back in about 7 seconds with nothing flagged (evidence/i4-live-check.md). What I learned: read the build error for where the tool was looking, not only for what it suggests. Its first suggestion would have pulled our heavy audio libraries into the website. Not tested yet: the Record button, which needs a microphone in a browser.

### 2026-12-18 · Opei (Evaluation) · Twi speech recognition on Colab, from a crash to a result
Nobody had a Twi number yet, and the Twi audio lived only on Elise's laptop. So I ran T2 and T3 myself on a free Colab
T4, from a notebook that downloads `Akan.zip` straight from Science Data Bank, unpacks it with Elise's T1 script and
rebuilds her exact 500-clip test set (the clip-list fingerprint and the counts matched hers). Claude watched the run
from my Google Drive while I was away and told me what each cell printed.

**What went wrong.** The first fine-tuning attempt kept 0 of 4,000 training clips and crashed with a division by zero.
The notebook skipped clips longer than 12 seconds, but these clips are about 23 seconds long, so every clip was
skipped. We raised the limit to 30 s and used batch 1 with 16 steps per update to fit the memory. Later, a re-run
landed on a runtime with no GPU (Colab had quietly given me a CPU), and the Drive connection failed once; I had to
disconnect, ask for a T4 again and reconnect Drive. Re-running everything also showed something useful: both
zero-shot models gave exactly the same WER the second time.

**What we found.** Whisper-small cannot do Twi (WER 6.62: it writes English-like text). The MMS Akan adapter gets
0.587 out of the box, and training only that small adapter for 102 minutes brings it to 0.449 [0.417, 0.486], with
CER 0.151. The drop is significant with intervals that re-draw speakers (evidence/t2-t3-twi-asr.txt).

**What I learned.** Check the data against the settings before a long run: one look at the clip lengths would have
saved the crash. And "it ran" is not "it used the GPU": read the first cell's output every time.

### 2026-12-17 · Opei (Evaluation) · Redesigning the web app
Once the site was live I went through it as a user and was not happy. When you pressed Record, the only sign anything was happening was a line of text, while every phone recorder shows the sound moving. The pages did not follow the design kit we agreed on, and the home page had a red wavy line under two words that looked like a spelling mistake. I asked Claude to redo the pages against the kit rule by rule. The Try page now draws the microphone level as moving bars with a running clock and a red recording dot, and warns if it hears almost nothing. The red line was meant as a "proofreader" highlight; it is now a hand-drawn circle around "nobody said". Every sentence in a note carries a mark in the margin (tick, ! or ?) instead of coloured badges, and the colours were checked by calculation, not by eye. We learned that a design rule only helps if someone checks the finished page against it; we only noticed once it was live.

### 2026-12-17 · Opei (Evaluation) · Finishing the results and ethics sections, and a stale headline number
Perfect's reminder listed my remaining work: the results section (3.6) with its fairness table and plot, the ethics
number slots, the limitations, and marking V2 to V4 done. Most of the writing already sat on my unpushed V2 branch, so
the first job was to bring in everything the team had merged today. That merge hit four conflicts. In PLAN.md I kept
Nana's corrected V3 row (he had reviewed and corrected the 20-sentence hand check) and my new V2 row. Perfect had
already written 3.7 Limitations on main, so I kept his version and changed only what my work makes out of date: his
bullet said our intervals are too narrow because they resample clips, which is true of the per-accent file he made
(evidence/v2-fairness-640.md), but my table re-draws speakers, so the bullet now says both things and adds that 38 of
our 45 accents have 5 or fewer speakers. I also found that his 3.3 already covers RQ1 in full, so I cut my RQ1
paragraph down to one sentence that points to 3.3, and cut the grounding paragraph that repeated Nana's 3.5. Section 3
has a three-page budget, and two people saying the same thing in different words would also have been a trap for the
integrator check.

**What went wrong.** While filling the ethics slot for the grounding check, I re-read the V4 evidence file and its
header still said "this file uses main's set", from before PR #19 was merged. #19 moved each invented sentence into its
own section of the note, as our note generator does, and I had noted at the time that this lowers the stress-setting
recall to 0.766. Nobody re-ran V4 after #19 merged, so the abstract, the conclusion, 3.5, Table 2, the website and the
learnings note all still said 0.809. I re-ran it on today's main: recall 0.766 (36 of 47 caught), precision 0.973. The
two extra misses are both invented "unsupported" sentences that cite a Twi turn, which the check cannot read, so the
Twi blind spot is a little bigger than we were saying. I updated every place that quoted the old number, rebuilt the
website's data file from the evidence (no hand-typed numbers), and logged the run in experiments/log.md.

A second, smaller catch: with speakers re-drawn, the held-out accents' change under fine-tuning (+0.111) has an
interval of [-0.124, +0.359], so it is not distinguishable from no change. The ethics section had said fine-tuning
"widened the gap because held-out accents got worse". I rewrote it to say the gap's point estimate doubled but our 62
held-out speakers cannot tell that apart from zero. Section 3.3 and the conclusion still say held-out accents "got
worse" without an interval; I added that to the integrator checks for Perfect and Nana instead of editing their text.

**What we did.** Figure 2 plots WER with speaker-level intervals for the eight test groups, drawn by a small script
straight from evidence/v2-fairness.md, with a test that fails if the picture and the evidence drift apart. Tables 3 and
4 now live in report/figures like Nana's Tables 1 and 2. The only slot left in my sections is the Twi WER, which waits
for Elise's T2.

**What I learned.** When a pull request changes an input, every number downstream of it has to be re-run before
merge, not just noted in a comment. A "this file uses the old set" line in an evidence header is a to-do that
nobody owns.

### 2026-12-17 · Nana (Notes) · Writing my report sections and checking everyone's numbers
I wrote §3.5 (notes and grounding), the abstract and introduction, §3.1 and §3.2, the conclusion, my contribution line and my part of the literature review, all from the evidence files. Trimming §3.5 to about 450 words taught me that the honest caveats matter more than the headline: the grounding check's high precision means little without saying that a third of true sentences rest on Twi it cannot read. While reviewing the 20-sentence hand check I found three Twi quotes that were really the English glosses, and fixed them from the scripts. The causes of the flags added up to 10, not 11. Rebuilding the old c08 transcript showed why: an injected error turned "Could you be pregnant?" into "Could you bu period?", so the Twi "daabi" was read as denying the period. For the literature review I only quoted numbers from abstract pages I could open; one paper (Asgari et al., 2025) stayed blocked, so it is cited without figures and marked (check). We also set two working rules: every figure and table lives in report/figures as its own file, and AI use is recorded only in docs/ai-tools-usage.md. As integrator I checked §1, §2, §3.3, §3.7 and §4 against the evidence. Most numbers were right; the problems were in the sentences around them, such as a list of "significant" accents that left out one significant loss. Later that evening Opei's re-run showed that my V4 numbers were out of date: #19 had changed the planted set after the evidence file was written, so recall is 0.766, not 0.809, and I had copied the old figure into the abstract, §3.5 and the conclusion. I had read the evidence file's own warning about this and missed that #19 had since merged. What I learned: a count that does not add up is worth chasing. And when a merged change alters an input, re-run the evidence built from it before quoting it. Not done yet: §3.4 and §3.6 are empty, Twi results wait on T2, and I1 is still open.

### 2026-12-18 · Opei (Evaluation) · Cutting the report to the page limit
With the Twi results in, the report finally had every section, and it was far too long. I built it the way a marker would see it (Word, 11 pt Times, normal margins, without images and reference lists) and it came to 11 pages against a limit of 7. Most of the excess was the same thing said twice: the held-out accent result appeared in §3.3, §3.6, §4, the abstract and the conclusion; the Twi blind spot in four places; the limits of the English run in both §3.3 and §3.7. I cut each repeat down to one home and let the other places point to it, kept every number with its evidence file, and trimmed my own sections (§3.6, §4) hardest. Two literature subsections were still empty headings, so I wrote short ones from sources already on our reading list, and checked the AfriSpeech-200 size on its dataset card instead of from memory. One sentence I first wrote claimed that Twi after fine-tuning is worse than every English group except the held-out accents; checking Table 4 and the per-accent figure showed that is false (Idoma is worse) and that the two test sets cannot be ranked anyway, so it now says exactly that. What I learned: a page limit is best met by finding where we repeat ourselves, not by shortening every sentence. Later the same morning Kobina asked for a stronger literature review, since it is worth 15%. I added seven papers that fit what we actually did (African-language ASR benchmarks that include Akan, a bias study, two ways of detecting unfaithful summaries, and the clinical-note shared task), reading each abstract before writing a sentence about it, and cut repeated sentences elsewhere to stay at seven pages.

### 2026-12-18 · Opei (Evaluation) · Closing the loose ends in PLAN before the PDF
Before the final PDF I went through PLAN.md and the report to see what was still open. My ethics section had every slot filled once the Twi run landed, but its header still said it was waiting for T2, so I set it to final and marked R4 done. The integrator row about the §4 Twi slot was still open for the same reason, and I closed it with the numbers it now cites. I1, the one-command pipeline, was never built: the web app runs transcript to note to flags and its Record button adds speech, but the ASR runs live in separate notebooks, so we marked I1 cut and wrote down why rather than leave it "todo". P0.9 turned out to be done, since every one of us has a merged PR. What I learned: a status line that is out of date reads like unfinished work to a marker, so the tidy-up matters as much as the last result.

### 2026-12-18 · Elise (Twi ASR) · Catching up and writing my contribution line
I came back to find that Perfect and Opei had covered T2 and T3 while I could not be reached, using my MMS adapter and
the T1 test split (PR #45). I had started a T3 subset script on a local branch; it duplicated work that was already
merged, so I did not push it. I wrote my line in the contributions section, kept short to match the trimmed lines in
#47, and it says plainly that the Twi runs were done by teammates covering me. What I learned: when you go quiet in a
sprint, check the PLAN cover notes and merged PRs first, before starting the next task on your own branch.

### 2026-12-18 · Elise (Twi ASR) · Checking Nana's report sections (R6)
My R6 job is to check the integrator's own sections, since nobody checks the checker otherwise. I checked them on
Opei's #47 branch, because that trimmed text is what goes into the PDF. I re-traced every number to its evidence file
and recounted the script turns and facts myself; they all matched. The one problem was a label: the abstract says the
fine-tune lowered WER "on those [six] accents", but the 251-clip group it quotes includes 58 Akan and Fante clips that
were never trained on, and two training accents are not in the test set at all. The number is right, the words around
it are not. I also caught, earlier today, that #47's §1 still called UGSpeechData "the largest" Akan set and said ASR
errors "make summaries worse", which our sources do not show; I asked Opei to soften both. What I learned: a correct
number can still carry a wrong claim if its group name is loose, so check what a group contains, not just its value.

### 2026-12-18 · Elise (Twi ASR) · Repo check, pass 2 (R8)
The team needed the repo check before submission, so I ran it on main as it stood instead of waiting for the last
four PRs. I used a fresh virtual environment built only from requirements.txt, and that is what found the real gap: my
own T1 manifest tests were quietly skipped, because openpyxl was never added to requirements.txt (my pass-1 run had it
installed by hand). I added it, and the suite went from 315 passed to 323 passed. Secrets, data files, big files and
personal data all came back clean, now and in history. The README map was missing the notebooks and .github folders,
and it described src/pipeline as if it worked, when it only holds an empty __init__.py; I fixed all three. What I
learned: a skipped test can look like a pass, so read the skip reasons, and test from a fresh install, not your own
machine.

### 2026-12-18 · Perfect (English ASR) · Opei did the Twi runs, and a merge of mine that doubled the contribution lines
I came back to the repo on Friday morning, the deadline day, because Opei said the Twi part was done. It was: Opei
had run T2 and T3 on a Colab T4 overnight (`evidence/t2-t3-twi-asr.txt`, merged in #45). On the 500-clip Twi test set
the MMS Akan adapter scores WER 0.5865, Whisper-small cannot do Twi (6.62), and fine-tuning the adapter gives 0.4493, a
drop of 0.137 with an interval that excludes zero when speakers are re-drawn. That ended my cover for Elise, so my
Twi branch was never needed and I never downloaded the 7.66 GB archive. I updated the PLAN cover note to say so.

I then reviewed and merged five more pull requests (#46, #47 from Opei; #49, #50, #51 from Elise) the same way as before:
secrets scan, current `main` merged in, tests (320 passed, 8 skipped; 321 after #47). I read #47's new 3.3 and 3.7
against the evidence and the numbers matched. One small inconsistency remains and is not mine to decide: 3.3 quotes the
paired overall change with the clip-based interval (p = 0.794) while the results text uses the speaker-based one
(p = 0.818).

**What I got wrong.** My merge script keeps both sides when two branches edit the same file. That is right for logs
and wrong for the contributions page: #47 had shortened the four bullets for the page limit, #49 still carried the old
long ones, and the script kept both, leaving eight bullets and an "Elise: TBD". I only noticed when I printed the file
after merging, which is why I now check merged files that are not logs. The fix keeps one bullet each (Elise's own, and
the short ones for the other three). It is made on a branch and still needs a pull request.

**What I learned.** A conflict script that never fails is not the same as a merge that is right. Files that are text
the reader sees (the report) need a look after every merge, not only the tests.
(Addendum, same day: the clip-based interval in 3.3 is replaced by the speaker-based one, +0.0149 [-0.0923, +0.1282],
p = 0.818 from evidence/v2-fairness.md, so 3.3 and the results text agree. The clip-based figure stays in
evidence/v2-fairness-640.md as the earlier run. Contributions page: all four bullets short, as decided with Perfect.)

### 2026-12-18 · Perfect (English ASR) · Reading the whole report once, and a clean build so no draft text reaches the PDF
With the pull requests merged, I read the merged report on `main` from the abstract to the conclusion and re-checked its
numbers against `evidence/`. The English and Twi tables, the speaker-based fairness table, the grounding figures (0.973
and 0.766, 26 of 84) and the error-propagation table all matched their files. What did not match was not a number but
leftover working text: every section file still carries its "Every claim cites a source we read... Results stay TBD"
line, owner and status lines, "checked by: nobody yet" labels and HTML comments, and section 3's header still said
"3.1-3.5 skeleton". Section 3.4 also ended in ",." after the CER interval.

**What we did about it.** I fixed the 3.4 typo directly. I did not delete the "checked by: nobody yet" labels from the
source files, because the team rule says an AI draft keeps that label until a person confirms it, and erasing it
would hide that nobody had. Instead I wrote `report/build_clean.py`, which joins the sections and drops those lines and
comments into `report/build/report-clean.md` (git-ignored) without touching the sources. Running it left no draft
marker in the output. It counts 4,424 words in total and about 3,690 without the source lists, of which about 385 are
table cells. At roughly 500 to 650 words a page that suggests 6 to 7 pages, but I could not build a real page count here
(no Word, pandoc or LaTeX), so that estimate is unconfirmed: Nana has to check it in the real build.

**What I learned.** "All numbers match" is not the same as "ready to hand in". The things a marker sees first (a status
line, a "TBD" sentence) are the things we least thought about. **Still open:** the real page count, whether anyone has
read the literature drafts, and the 3.2 consultation counts, which I did not verify against the scripts.

### 2026-12-18 · Perfect (English ASR) · Making PLAN say what is true
Before the PDF, PLAN.md still described a project that was less finished than the repo was. R1, R2, R3 and R5 said
"doing" while their text was merged, R5 even said Elise's line was empty after #49 had added it, and the deliverables
checklist listed the five report sections as `todo`. A marker reading PLAN would think we had not finished. I checked
each row against the files first: all four R rows and the five section rows have merged text, so I changed them to
`done`, with the real caveats kept in the cell (AI drafts, abstracts checked but papers not read in full, "checked by:
nobody yet", Elise to confirm R1). I left P0.2, P0.3 and P0.6 alone: every ADR is still "proposed" and the reading
list has no "read by" names, so calling them done would claim something the files do not show. I also left R6, R7, R8,
the PDF, the page count and the Canvas upload, which are not finished. **What I learned:** a status table is part of
the evidence, so it can be wrong in both directions, and the safe fix is to change only what a file proves.

### 2026-12-18 · Nana (Notes) · Correcting the Twi line in consultation c03
Opei's grounding experiment (#55) asked me to check one Twi line in c03, turn 2. The script said "Mente sukyerɛ dodo"
with the gloss "I feel very thirsty", but Gemini translated it differently and the LLM judge misread it in the same
way, and it was the only extra false flag the machine gloss added. I could not settle it myself (a web search found no
dictionary entry), so I changed the line to "Mete nsuo kɔm paa", which also means very thirsty, in the source script,
the app copy (via `python app/sync.py`) and the example data for the website. The English gloss, the facts and the
reference note stay the same. The full test suite passed afterwards (314 passed, 12 skipped). **Not done:** the 220
generated notes and the V4 and #55 numbers were produced from the old wording and are not re-run, and a Twi speaker has
not yet confirmed the new line, so the "checked by Kobina" mark in the script refers to the old text. Opei re-scores
after #55 merges. **What I learned:** a script line checked once can still be wrong, and an independent reading by a
second model is a cheap way to find it.
### 2026-12-18 · Opei (Evaluation) · Letting the grounding check read Twi, and testing an LLM judge against it
The grounding check could not read Twi, so almost a third of the true note sentences came back "unverifiable". We had
only measured the best case, using the scripts' own English translations. Today we ran the realistic version: Gemini
translated the 39 Twi turns and the same rules ran on that. It matched the best case on recall (0.957) and added one
false alarm, where Gemini read a Twi word in c03 as "diabetes" instead of "thirst" (the judge misread the same
sentence), so that word is worth a second look by a Twi speaker. We also asked Gemini directly whether each sentence
was supported. It caught all 47 planted errors, but most of its 5 false alarms were diagnoses the doctor never said
in those words, the same weakness our rules have, and it costs a model call per note. The first try was blocked
because the new cloud session had no key; once the key was saved as an environment secret the run took one sitting
and the key never touched a file. Adding a fourth table row pushed the report over the page limit, so we trimmed
repeated sentences in §3.5, §3.6 and §4 until the measured length was back under the previous version. The table
test caught that report/figures/tab3 no longer matched §3.5, so we updated both. What we learned: a translation step
closes the Twi gap on clean scripts, but we have not tested it on damaged transcripts, and 47 planted errors are too
few to say the judge never misses.

### 2026-12-18 · Opei (Evaluation) · The Twi "mistranslation" was our mistake
Gemini's one extra false alarm came from c03, where it read our Twi line as "diabetes" instead of "thirst". Nana
checked the line and found our Twi was wrong ("Mente sukyerɛ dodo"), not the model, and corrected it to "Mete nsuo
kɔm paa" on main. We re-ran only c03 (one gloss call and five judge calls; the other answers are saved) and re-scored:
the machine gloss now matches the hand-written gloss exactly (recall 0.957, precision 0.900), and the judge's
precision rose from 0.904 to 0.922, leaving only diagnoses the doctor never said in those words as its false alarms.
What we learned: when a model disagrees with our reference, check the reference too.

### 2026-12-18 · Nana (Notes) · Limitations: the reworded c03 line and the review wording
After correcting the c03 Twi line I traced where it reaches the report. Table 3, the abstract, §3.5, §4 and the
conclusion were already re-scored in #55. The 220 generated notes and the error-propagation numbers still come from the
old wording, so §3.7 now says so in one sentence instead of implying they were re-run. I also changed the §3.7 line
about the 20-sentence check to say it was reviewed and corrected by one team member, as the project rule on how we
describe our tools requires. **Not done:** the c03 notes and Table 5 are not regenerated. **What I learned:** a fix to
one input line has to be followed to every number built on it, and where we cannot re-run, the report should say so.

### 2026-12-18 · Nana (Notes) · Making the website lighter
The site had grown crowded: six menu items, long text on Home, How it works and Results, and a Try page that put three
kinds of text before the thing a visitor came to do. We cut the words rather than the claims: Home lost the repeated
"three questions" block, How it works went from about 760 to about 400 words, and the licence table and test-set table
are folded away. The Try page now has one way in at a time (record, upload or a sample), the short disclaimer right
under it, and the transcript and checked note below; "Try it live" is the last menu item. Several of my first edits
overshot (a filled button that looked selected, a recorder I restyled when only its spacing needed to shrink) and were
undone after you looked at them in the browser. **Not done:** no light and dark toggle (the page already follows the
system setting), no number or evidence file changed, and the live site still shows the old version until it is
redeployed. **What I learned:** I cannot see the pages, so each visual change needs the owner's eyes, and a small
request should get a small edit.
### 2026-12-18 · Nana (Notes) · Building the PDF and stating the c03 limit plainly
Opei's #57 (a PDF-ready build of the report text) conflicted with #55 in the AI-use log; I merged it on a new branch,
kept both sets of rows, and the tests pass (322 passed, 12 skipped). I rendered the report text with Times 11 pt, A4 and
2.54 cm margins in a headless browser, since pandoc and Word were not on this machine: without images and the source
lists it is 7 pages, with the last page about 60% full; with the figures and sources it is 9. I also rewrote the §3.7
sentence about the c03 Twi line: the old wording made the note model read it as "does not feel the diabetes much", so
none of the 40 c03 notes records the excessive thirst, and the sentence now says that c03 recall is understated. **Not
done:** the c03 notes are not regenerated, and the layout in Word may differ by a few lines from this render.
**What I learned:** the first description of a limit ("reworded") was too soft once we had looked at the stored notes.

### 2026-12-18 · Opei (Evaluation) · Course code on page 1
Before the Canvas upload we noticed the report's page 1 and the README said ICS554 while the website said ICS4554. I confirmed the course is ICS4554, so the README, the brief note and the PDF title line in report/build_clean.py now say ICS4554. Small, but it is the first line a marker reads.

### 2026-12-18 · Nana (Notes) · The AI declaration and the report PDF
The brief allows no more than two lines for an AI declaration, so the report now ends its text with one run-in paragraph
that names the assistant, points to docs/ai-tools-usage.md and says we checked its output and own the content. I took the
AI sentences out of Elise's and Opei's contribution lines, because the declaration now covers everyone. I also rebuilt the
PDF in the ACL paper layout and made an editable Word file; both are kept outside the repository, in the course folder,
because the PDF is not meant to be committed. Before that I recomputed the numbers in every table and the abstract
against the evidence files and found no mismatch beyond the c03 limit already stated in section 3.7. **Not done:** the c03
notes are not regenerated, the Word layout was not opened in Word by me, and the usage log has no entries by Perfect, so
the declaration may be incomplete for Perfect. **What I learned:** a rule about length (two lines) is easier to meet by
cutting a whole sentence than by trimming each one.

### 2026-12-18 · Nana (Notes) · Fixing what a reviewer found in the PDF
A reader went through the 8-page PDF against the repository and listed inconsistencies. I checked each against the file it
points to before changing anything. Nine were real and are fixed in the text: I had written "none of the 40 c03 notes" when
the main run has 22 (the other 18 are from the superseded pilot run); the hand-check sentence said all 11 flagged sentences
had garbled drug names or numbers, but the evidence says 6, 4 and 1; "N2 flags 3 of them" is true only with the Twi gloss;
Pratap et al. (2023) and the Ghana Standard Treatment Guidelines were cited but not listed; Elise's line credited Perfect
for running T2 and T3, which the log credits to Opei; Table 1's label said "accents E3 trained on" for a group that also
holds Akan and Fante clips; Table 5 showed four of eight levels without saying so; and the report did not mention that the
Akan data has no dialect label, is 58% male and covers ages 15 to 71. **Not done:** the spelling of Elise's surname, who
wrote scripts c02 to c10, Perfect's missing AI-log entries, the figure wording and rounding items, and the repo-level
status rows are left to their owners or to a later pass. **What I learned:** my own sentence about 40 notes was wrong in
the same way the hand-check sentence was: I counted files, not the run the table uses.

### 2026-12-18 · Opei (Evaluation) · Trimming the literature review for the page limit
Measured at Times New Roman 11 pt on A4, without source lists and figures, the report ran past 7 pages. The literature review was the longest section, so I cut 195 words from its prose (794 to 599) without dropping a claim the rest of the report leans on: shorter sentences in each subsection, and three side citations removed (Ritchie 2022, Feng 2021, Manakul 2023) with their source entries. I also removed the working note "(Built from PLAN.md owners and docs/journey.md entries.)" from §5, which was printing in the PDF. In our LibreOffice build the text now fills 7 pages and only the conclusion (about 120 words) runs onto page 8. Each subsection's author should read their part once.

### 2026-12-18 · Nana (Notes) · Clearer home banner
The home banner said "Clinic notes that show what nobody said", which read as unclear. We replaced it with "Write clinical note. Check every sentence.", set on two lines, with "clinical" in the accent colour and a ring around "every". Our first try put the ring around a whole phrase, and it ran off the edges, so it now rings one word. A highlighter-style band failed the site's design-rule test, which forbids gradients, so "clinical" is underlined instead. **What I could not test:** how it looks in every browser; only the site tests and a local run were checked.

### 2026-12-18 · Nana (Notes) · Tighter report wording
Before the upload we tightened the wording of the report sections (abstract, introduction, problem, literature, solution, ethics, contributions, conclusion) and added the "no gloss, unverifiable = flag" row to Table 3, which matches evidence/v4-grounding-planted.md. The edit also removed some side citations from the literature review; I checked that every author still cited in the text has a source entry. **What I could not test:** a full read-through of the new wording by each section's author, and the page count of the rebuilt PDF.

### 2026-12-18 · Perfect (English ASR) · Plain-words pass over the website
Nana had just changed the home headline to "Write clinical note. Check every sentence.", and when I read it as a first-time visitor it did not say what the site does, and "Write clinical note" was missing an "a". I rewrote the hero (what you put in, what you get, what the check does, plus a "research prototype, fictional consultations" line) and then read every other page the same way. What I found: the Try page had a dropdown called "Recognition errors (word error rate)" and two near-identical buttons, the Results intro said "Three questions" above four sections, and Results and How it works opened with jargon (LoRA, WER, SOAP). I changed only the wording, kept every element id, and put a "Short answer" line at the top of each result. I left out "you can trust" from the headline on purpose, because we have not earned that claim. **What I could not test:** how the pages look in a browser (only the 24 site tests and a local server response were checked), and whether a real first-time visitor understands it; the Try page's three input tabs are still in the old order.
### 2026-12-18 · Perfect (English ASR) · The course brief arrives, and the report goes into LaTeX
Until now we had worked from the rubric weights written in our own docs, and I had told you I could not find a separate
research paper in the repo. You then pasted the actual brief (ICS4554 Final Project, Fall 2026). It settled three things:
the report is the paper (4 to 7 pages, excluding references and images, with five named sections and the GitHub link
on the first page), the deliverables are only the GitHub repository and the Canvas upload, and no presentation or viva
is required, so R7 in PLAN is not needed. Our merged sections already used the five required headings.

You asked for the paper in LaTeX. I wrote `report/latex/main.tex` from the merged sections and the evidence files, with
the five sections, the figures, five tables, an author-year bibliography built only from sources already in the
reading list and the section source lists, and the repo link under the title. Two mistakes in the markdown surfaced while I
copied it: Elise's contribution line said Perfect and Opei ran T2 and T3, when only Opei did, and the Hausa 0.43 vs Setswana
0.23 gap in section 1 comes from the 205-clip pilot, not the 640 set. I wrote the LaTeX with the true versions and left the
markdown for the owners to correct.

**What I could not do.** There is no LaTeX on this machine, so I never compiled it and cannot give a page count. I checked
what a script can: braces and environments balance, every citation has a bibliography entry, every figure path exists, there
are no stray `%` or underscores. Some bibliography entries have only the details the reading list holds (for example
Wiafe's first-author initials), so they read "et al." and should be completed from the papers. **What I learned:** a brief
is worth reading on day one; we spent two days tracking a rubric we had only second-hand.

### 2026-12-18 · Perfect (English ASR) · A token cap on Whisper's output, and what it did to the fine-tune result
Nana's conclusion said we would "guard against loops", and I asked what that meant and then fixed it before submission. First I checked what the 12 zero-shot and 8 LoRA "loop" clips really were: by a rough letter-count rule (evidence/e3-640-loops-classified.txt), 7 of 12 and 3 of 8 were not loops at all but references written with the spaces missing, which makes a correct transcript look twice as long. The real runaways were 5 and 5, and three LoRA clips alone produced 619 of its 1,043 inserted words. Then I added an opt-in cap on how many words Whisper may write for a clip (8 tokens per second of audio plus 24), chosen only on the 205 dev clips so the 640 test clips stayed unseen, and re-ran both models on the same 640 clips (about 45 minutes). The overall WER went from 0.4340 to 0.4175 for zero-shot and from 0.4490 to 0.3850 for LoRA, so with the cap the fine-tuned model is no longer worse overall. Held-out accents still got worse after fine-tuning (0.4761 to 0.5018). Not fixed: 8 LoRA clips are still more than twice the reference length. I also did not compute a bootstrap interval for the guarded runs, and Table 1 keeps the unguarded numbers. With Nana's go-ahead (he was unavailable) I changed his §3.3 findings, the §3.7 limitation and the conclusion to say this: the guarded numbers are in the text, flagged as single runs with no interval, and the conclusion now says the pipeline is a drafting aid that a doctor signs. **What I learned:** I had been calling everything over 2x a "loop", and looking at the clips changed what the number meant. **What I could not test:** one run per model, no seeds to vary (greedy decoding), and the cap was never tried on Twi.

### 2026-12-18 · Opei (Evaluation) · Problem section against the rubric
Checked §1 against the rubric's four questions. The African context and the technical difficulty were well covered, but the societal side (why notes matter, who is hurt when recognition is worse for some speakers) was only implied and had no citations. Added two sentences that use sources already in our reading list: Tierney et al. (2024) for the documentation burden and AI scribes, Koenecke et al. (2020) for unequal recognition errors, and a "compounding errors" bullet citing Sanni et al. (2025) and Maynez et al. (2020).
### 2026-12-18 · Perfect (English ASR) · Putting an interval on the capped result
After PR #66 the report said the capped numbers had no interval, so I scored them the same way as V2 (paired, bootstrapped over speakers, seed 42). The answer is that the capped fine-tune is not significantly better overall: LoRA minus zero-shot is -0.0325 [-0.0855, +0.0251], p = 0.263, and on held-out accents +0.0258 [-0.0952, +0.1533], p = 0.734. Ghana is still a clear gain (-0.1070). So the cap moves the point estimate the right way but we cannot claim an English win, and I changed §3.3, §3.7 and the conclusion to say exactly that instead of "removed much of the loss". **What I could not test:** one run per model; the 237 speakers are thin per accent.

### 2026-12-18 · Nana (Notes) · Home banner spacing
On the home page the ring around "checked" sat too tight on the word, so it now has more space inside, and the example box on the right is a little wider so its text takes fewer lines and the box stays short. Only the stylesheet changed. **What I could not test:** the exact look in every browser and screen size; only the site tests and a local run were checked.

### 2026-12-18 · Opei (Evaluation) · Code tidy for the coding-organisation criterion
Checking the repo against the rubric's "is your code well written and organised?" turned up three things a marker could see. `src/pipeline/` was an empty package (the joined-up run, I1, was cut; the web app and the evaluation scripts already join the stages), so we removed it and its README row. There was no automatic test run, so we added a small GitHub Actions workflow that installs requirements.txt and runs pytest on every push and pull request; in a fresh virtual environment with only requirements.txt the suite gives 343 passed, 2 skipped. A code checker (ruff, error rules only) found three unused imports, which we deleted. Lesson: an empty folder reads as unfinished work, even when the README admits it.

### 2026-12-18 · Opei (Evaluation) · Literature review: state of the art on note generation and hallucination detection
Checking §2 against the rubric (2b broad awareness, 2d state of the art) showed one thin spot: nothing on how others benchmark note generation from consultations or how hallucinations are detected, which is exactly what our grounding check competes with. SelfCheckGPT had been cut in this afternoon's trim to save space. We added one sentence that cites ACI-Bench (Yim et al., 2023) and SelfCheckGPT (Manakul et al., 2023) and says how our check differs (source-based, with rules a doctor can follow). Both papers were already in knowledge/reading-list.md with their abstracts read. Lesson: when trimming for length, keep at least one citation per strand the rubric asks about.

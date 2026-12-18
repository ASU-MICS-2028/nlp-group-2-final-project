# Learnings: Evaluation and ethics numbers

Owner: Opei   Backup: Nana

## What was done
- 2026-12-15 · Medical term list for medical-term recall (V1). A plain WER treats "the" and "paracetamol" the same,
  but a wrong drug name is far worse, so we also score how many *medical* words the ASR gets right. The metric needs
  to know which words count as medical: `src/evaluation/medical_terms.txt` (1,325 terms). Sources: drugs and
  conditions from script c01, words mined from all 5,051 AfriSpeech-200 clinical transcripts (dev + test), and
  common Ghanaian drugs and conditions (checked by Kobina). How it was built: data_scripts/medical_terms/README.md.

## How to check it
(exact commands or files)
- `pytest tests/test_medical_terms.py` (every term survives our WER normaliser unchanged; no duplicates)
- `python -m pytest tests/test_cer.py tests/test_term_recall.py tests/test_note_metrics.py tests/test_stats.py`
  (evidence/v1-pytest.txt: 39 passed; whole suite 130 passed, 1 skipped for gradio)
- `python -m evaluation.validate_note_metrics` (after #4, #5, #6 merge; evidence/v1-note-metrics-validation.txt)
- `python -m pytest tests/test_fairness.py` (5 tests); `python -m evaluation.fairness --run A=a.csv --run B=b.csv --heldout x,y`
- `python -m pytest tests/test_error_injector.py` (evidence/x3-injector-pytest.txt: 25 passed)
- `python -m evaluation.error_injector --scripts data_scripts/consultations --out runs/x3 --terms src/evaluation/medical_terms.csv`
- `python -m evaluation.run_x3 survival --scripts data_scripts/consultations --transcripts runs/x3` (evidence/x3-fact-survival.txt)
- `python -m pytest tests/test_run_x3.py` (4 tests)
- same survival command on transcripts made with `--mix-from evidence/e2-whisper-small-zeroshot.csv` (evidence/x3-fact-survival-measured-mix.txt has the exact commands)

## Glossary (every technical term in one line)
- medical-term recall: of the medical words in the reference, the share the ASR transcribed correctly.
- Zipf frequency: how common a word is in general English, on a 0-8 log scale (wordfreq); below 3.3 = rare, so likely jargon.
- datasets-server: Hugging Face's web API that returns a dataset's rows as JSON, so we can read transcripts without downloading audio.

- 2026-12-15 · V1 metric functions, each with pytest on hand-worked examples (39 tests):
  - `src/evaluation/cer.py`: CER = WER on characters, same normalisation as WER (ADR-6), spaces count.
  - `src/evaluation/term_recall.py`: medical-term, drug and dose recall of ASR output (dose = number + unit).
  - `src/evaluation/note_metrics.py`: the note EVALUATOR. Fact recall against the gold `key_facts`, and which note
    sentences are unsupported (no fact matched, a number not in the matched fact, an unknown drug, or a
    contradiction such as "cough" against the gold "no cough"). Also precision/recall/F1 for flags (X5).
  - `src/evaluation/stats.py`: bootstrap 95% intervals, the paired bootstrap test, and the best-to-worst group gap.
    The gap has a winner's curse: we pick the best and worst group on the same data we measure, so the observed gap
    leans high, most of all with small accent groups. After Nana's review on #9 (2026-12-16) every resample redraws
    all groups and picks best and worst again, and `same_pair_share` says how often the real pair came out again.
    Report the gap with that interval and say it leans high.
  - `src/evaluation/validate_note_metrics.py`: checks the evaluator on our 10 scripts and 47 planted notes.
- What went wrong and what we did: the first version marked only 37 of 47 planted errors, and it missed every
  "negation flip" where the gold fact said "no cough" and the note said "cough". We added the contradiction rule,
  and we made numbers count only if they sit in the fact the sentence matched. That fixed it, but "return if fever"
  then counted as contradicting "no fever", so an "if" clause is now treated as advice, not a statement. Result:
  45 of 47 planted errors marked. The 2 misses are wrong drugs (Ringer's lactate, ipratropium) that are not in our
  term list. On correct reference notes 3 of 84 sentences are wrongly marked, all paraphrases ("not controlled"
  for "uncontrolled", "SP" for the full drug name, "vomiting blood" for "bleeding signs").
  Evidence: evidence/v1-note-metrics-validation.txt.
- 2026-12-15 · V2 fairness table tool (`src/evaluation/fairness.py`): for one or two ASR runs on the same clips, WER,
  CER and drug recall per accent with 95% intervals, the best-to-worst gap, seen vs held-out accents, and a paired
  test between the runs (overall and per accent). Dry run on Prosit 3's 20 clips reproduces our old numbers exactly
  (Whisper 0.3065, RNN 1.0217) and shows something we never reported: on 20 clips the Whisper WER interval is
  [0.196, 0.461], so a single 20-clip WER is very uncertain (evidence/v2-fairness-dryrun-prosit3.md).

- A blind spot Nana found (review on #9): in c10-wrong_drug the evaluator misses the swap AND fact recall does not
  drop, so the salbutamol fact still counts as found in a note where salbutamol was replaced. A fact can match on its
  other words (dose, "inhaler") without its drug word. Check this case first in the 20-sentence hand check (V3).
- Honest limit: the rules were tuned on the same 10 scripts they are checked on, so the numbers above are a sanity
  check, not an unbiased accuracy. V3 therefore includes a hand check of the evaluator on real LLM notes (PLAN.md).
- CER: character error rate, (S + D + I) / reference characters; "fever" vs "fiver" = 1 / 5 = 0.20.
- fact recall: gold facts found in a note / gold facts in the script.
- unsupported sentence: a note sentence that no gold fact backs up (our measure of invented content).
- evaluator vs system: the evaluator reads the gold facts; the grounding check (N2) only reads the transcript.
- bootstrap: re-draw the test items with replacement many times to see how much a score wobbles.
- 95% interval: the middle 95% of the bootstrap scores (2.5th to 97.5th percentile).
- paired bootstrap: both systems scored on the same re-drawn items, so only the systems differ.
- best-to-worst gap: worst group score minus best group score (e.g. accents), with its own interval.
- 2026-12-15 · Error injector for the WER curve (V3, X3): `src/evaluation/error_injector.py`. It damages a script's
  correct turns to a chosen WER (0 to 40%), so N1 can write notes from each level and we can draw note quality
  against WER. Substitutions change numbers into other numbers (dose errors), change one letter the way Whisper did
  in Prosit 3 (laxative -> lexative), or swap in another word; drug names are hit 3 times as often. The S:D:I mix is
  an assumption (60/20/20) until Perfect's E2 output gives a real one (`--mix-from`). What went wrong: the WER
  alignment sometimes counts two neighbouring edits as one, so the first version came out up to 0.03 below target;
  it now adds errors until the measured WER reaches the target. All 180 transcripts are within 0.014 of target
  (evidence/x3-injector-check.txt). Second thing that went wrong (found by Nana in review, 2026-12-16): the first
  version also normalised the transcript the note generator sees, so "38.9" became "38 9" and sentence ends
  disappeared even at 0%. Real Whisper output keeps both, and the fact checker reads "38.9" as one number, so the
  whole curve was pushed down. Now the generator gets the text with case, punctuation and decimals, and only the
  WER is measured on the ADR-6 normalised form. A word such as "38.9" is never deleted and is changed on one side
  only, so it costs exactly one counted error.
- Limits to state with X3: Twi turns get the same kind of damage as English (one-letter near misses, and English
  filler insertions such as "the" and "and" inside Twi sentences, at the same rate). Real Twi ASR errors will look
  different, so the curve is an English-error model applied to a mixed transcript; X7 checks real recordings
  against it. We first tried to learn the error pattern from Prosit 3's 20 Whisper clips, but
  most of those errors are glued reference words ("loopdiuretic") and dictated punctuation ("full stop"), which a
  spoken consultation does not have, so we did not use them.
- error injection: damaging a correct transcript on purpose to a known WER, to test what happens downstream.
- S:D:I mix: the share of substitutions, deletions and insertions among the errors.
- seed: the number that fixes the random choices, so the same command gives the same damage.
- 2026-12-15 · X3 scoring (`src/evaluation/run_x3.py`) and a first X3 result: how many gold facts can still be read
  in the damaged transcript at each WER (fact survival). At 10% WER 77% survive [71%, 83%], at 20% 64%, at 40% 39% (re-run after the decimal fix on #10)
  (evidence/x3-fact-survival.txt). This is a ceiling for the note, not note quality: the note part of the same script
  runs as soon as N1 writes notes. 57 of 124 facts cannot be checked this way: 41 are spoken in Twi or mixed turns,
  16 are paraphrased or inferred by the doctor. To get this far the evaluator now reads number words ("four" -> 4) and
  everyday phrases ("twice a day" -> "twice daily", "percent" -> %); its results on the planted notes did not change.
- 2026-12-16/17 · X3 re-run with the error mix our own Whisper makes (evidence/x3-fact-survival-measured-mix.txt).
  On the fair 640-clip set E2's errors are 56% substitutions, 7% deletions, 37% insertions once spoken punctuation
  ("full stop") is left out, not the 60/20/20 we had guessed. Fewer deletions means fewer lost facts: at 10% WER 81%
  survive (was 77%). At the WERs our models really reach on that set, 46% [41%, 53%] survive at E2's 0.43 and 49%
  [43%, 56%] at E3's 0.45. We first anchored on the 205-clip pilot (0.31/0.28) and had to redo it: anchor on the
  fair test set, and an assumed error mix can move the headline by 5 points.
- fact survival: share of gold facts still readable in the damaged transcript; the most a note could report.
- 2026-12-17 · First real notes (N1, gemini-4-hydrogen) and their scores (evidence/n1-llm-notes-scored.txt,
  `src/evaluation/run_llm_notes.py`). 220 notes, none failed. Fact recall drops from 76% on clean transcripts to 63%
  [58%, 68%] at the WER our zero-shot Whisper reaches on the 640-clip test set (0.43), and 62% at the fine-tuned
  model's 0.45. The grounding check flags more as transcripts get worse (3% to 10%). Lesson: our evaluator calls 35% of sentences 'unsupported' even in clean notes, because the LLM
  writes true things that are not on our gold-fact list. A gold-fact list measures recall well and invention badly,
  so we need a hand check before we report any invented-content rate.
  The check of 20 sentences (evidence/v3-handcheck.md; reviewed and corrected by Nana) found no
  invented sentence; every grounding-check flag in the sample was a true sentence whose drug name or number had been
  garbled by the recognition errors, plus one negation false alarm ("so you do not forget"). One sentence was wrong
  because it copied a recognition error ("cannot stool"), which a transcript-based check can never catch.
- 2026-12-17 · V2 fairness table on the 640 clips (evidence/v2-fairness.md). The intervals now re-draw speakers, not
  clips (`--speakers`): clips from one voice are not independent, so a clip bootstrap is too sure of itself for small
  groups (Ghana has 13 speakers). Plain Whisper is worst on accents it never saw (0.52 vs 0.38). Fine-tuning helped
  Ghanaian speakers most (0.34 -> 0.23) but made the unseen accents worse, so the best-to-worst gap doubled. Lesson:
  "better on average" and "fairer" are different questions, and one fine-tune can move them in opposite directions.

Viva practice: pending

## Viva practice (optional; AI may draft questions and answers; add "checked by: <name>" once a human confirms them)
1. Q:
   A:
2. Q:
   A:
3. Q:
   A:
4. Q:
   A:
5. Q:
   A:

## Sources used
- Olatunji et al. (2023), AfriSpeech-200, TACL (https://aclanthology.org/2023.tacl-1.93): sure
- wordfreq Python package (https://pypi.org/project/wordfreq/): sure
- Efron and Tibshirani (1993), An Introduction to the Bootstrap, Chapman & Hall (percentile interval): sure it exists; chapter number not checked
- Koehn (2004), Statistical Significance Tests for Machine Translation Evaluation, EMNLP (https://aclanthology.org/W04-3250/): sure (paired bootstrap)

## Web app redesign (2026-12-17)
- Checking a page against the design kit is a list, not a feeling: grep for gradients, thick side borders, uppercase labels and middots; compute contrast ratios; measure page width at 390 px. The machine-checkable rules live in `tests/test_web_app.py`.
- A recorder must show it is listening. The Web Audio `AnalyserNode` gives the loudness many times a second; we draw it as bars, so silence (a muted microphone) is visible before you waste a recording.
- Not tested: the Record button on the live Vercel site, and real Twi speech through Gemini.

## 2026-12-17: speaker-level intervals and re-running after an input changes
- Figure 2 (report/figures/fig2-fairness.png) is drawn from evidence/v2-fairness.md by make_fig2_fairness.py; a test
  fails if the picture and the evidence drift apart. Dots are WER, lines are 95% intervals that re-draw speakers.
- Re-drawing speakers matters: the held-out change under fine-tuning is +0.111 with interval [-0.124, +0.359], so with
  62 speakers we cannot say held-out accents got worse, only that the point estimate did.
- V4 was re-run after #19 changed the planted notes: stress recall 0.766 (36/47), not 0.809. Rule: when a PR changes an
  input file, re-run every evidence file built from it before the PR merges (experiments/log.md row V4-rerun).

# Learnings: Evaluation and ethics numbers

Owner: Opei   Backup: Nana

## What was done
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
- A blind spot Nana found (review on #9): in c10-wrong_drug the evaluator misses the swap AND fact recall does not
  drop, so the salbutamol fact still counts as found in a note where salbutamol was replaced. A fact can match on its
  other words (dose, "inhaler") without its drug word. Check this case first in the 20-sentence hand check (V3).
- Honest limit: the rules were tuned on the same 10 scripts they are checked on, so the numbers above are a sanity
  check, not an unbiased accuracy. V3 therefore includes a hand check of the evaluator on real LLM notes (PLAN.md).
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
- 2026-12-15 · X3 scoring (`src/evaluation/run_x3.py`) and a first X3 result: how many gold facts can still be read
  in the damaged transcript at each WER (fact survival). At 10% WER 77% survive [71%, 83%], at 20% 64%, at 40% 39% (re-run after the decimal fix on #10)
  (evidence/x3-fact-survival.txt). This is a ceiling for the note, not note quality: the note part of the same script
  runs as soon as N1 writes notes. 57 of 124 facts cannot be checked this way: 41 are spoken in Twi or mixed turns,
  16 are paraphrased or inferred by the doctor. To get this far the evaluator now reads number words ("four" -> 4) and
  everyday phrases ("twice a day" -> "twice daily", "percent" -> %); its results on the planted notes did not change.

## How to check it
(exact commands or files)
- `python -m pytest tests/test_cer.py tests/test_term_recall.py tests/test_note_metrics.py tests/test_stats.py`
  (evidence/v1-pytest.txt: 39 passed; whole suite 130 passed, 1 skipped for gradio)
- `python -m evaluation.validate_note_metrics` (after #4, #5, #6 merge; evidence/v1-note-metrics-validation.txt)
- `python -m pytest tests/test_error_injector.py` (evidence/x3-injector-pytest.txt: 25 passed)
- `python -m evaluation.error_injector --scripts data_scripts/consultations --out runs/x3 --terms src/evaluation/medical_terms.csv`
- `python -m evaluation.run_x3 survival --scripts data_scripts/consultations --transcripts runs/x3` (evidence/x3-fact-survival.txt)
- `python -m pytest tests/test_run_x3.py` (4 tests)

## Glossary (every technical term in one line)
- CER: character error rate, (S + D + I) / reference characters; "fever" vs "fiver" = 1 / 5 = 0.20.
- fact recall: gold facts found in a note / gold facts in the script.
- unsupported sentence: a note sentence that no gold fact backs up (our measure of invented content).
- evaluator vs system: the evaluator reads the gold facts; the grounding check (N2) only reads the transcript.
- bootstrap: re-draw the test items with replacement many times to see how much a score wobbles.
- 95% interval: the middle 95% of the bootstrap scores (2.5th to 97.5th percentile).
- paired bootstrap: both systems scored on the same re-drawn items, so only the systems differ.
- best-to-worst gap: worst group score minus best group score (e.g. accents), with its own interval.
- error injection: damaging a correct transcript on purpose to a known WER, to test what happens downstream.
- S:D:I mix: the share of substitutions, deletions and insertions among the errors.
- seed: the number that fixes the random choices, so the same command gives the same damage.
- fact survival: share of gold facts still readable in the damaged transcript; the most a note could report.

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
- Efron and Tibshirani (1993), An Introduction to the Bootstrap, Chapman & Hall (percentile interval): sure it exists; chapter number not checked
- Koehn (2004), Statistical Significance Tests for Machine Translation Evaluation, EMNLP (https://aclanthology.org/W04-3250/): sure (paired bootstrap)

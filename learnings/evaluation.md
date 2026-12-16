# Learnings: Evaluation and ethics numbers

Owner: Opei   Backup: Nana

## What was done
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

## How to check it
(exact commands or files)
- `python -m pytest tests/test_error_injector.py` (evidence/x3-injector-pytest.txt: 25 passed)
- `python -m evaluation.error_injector --scripts data_scripts/consultations --out runs/x3 --terms src/evaluation/medical_terms.csv`

## Glossary (every technical term in one line)
- error injection: damaging a correct transcript on purpose to a known WER, to test what happens downstream.
- S:D:I mix: the share of substitutions, deletions and insertions among the errors.
- seed: the number that fixes the random choices, so the same command gives the same damage.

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

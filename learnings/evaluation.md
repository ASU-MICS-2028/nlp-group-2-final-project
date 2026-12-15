# Learnings: Evaluation and ethics numbers

Owner: Opei   Backup: Nana

## What was done
- 2026-12-15 · Error injector for the WER curve (V3, X3): `src/evaluation/error_injector.py`. It damages a script's
  correct turns to a chosen WER (0 to 40%), so N1 can write notes from each level and we can draw note quality
  against WER. Substitutions change numbers into other numbers (dose errors), change one letter the way Whisper did
  in Prosit 3 (laxative -> lexative), or swap in another word; drug names are hit 3 times as often. The S:D:I mix is
  an assumption (60/20/20) until Perfect's E2 output gives a real one (`--mix-from`). What went wrong: the WER
  alignment sometimes counts two neighbouring edits as one, so the first version came out up to 0.03 below target;
  it now adds errors until the measured WER reaches the target. All 180 transcripts are within 0.01 of target
  (evidence/x3-injector-check.txt). We first tried to learn the error pattern from Prosit 3's 20 Whisper clips, but
  most of those errors are glued reference words ("loopdiuretic") and dictated punctuation ("full stop"), which a
  spoken consultation does not have, so we did not use them.

## How to check it
(exact commands or files)
- `python -m pytest tests/test_error_injector.py` (evidence/x3-injector-pytest.txt: 23 passed)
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

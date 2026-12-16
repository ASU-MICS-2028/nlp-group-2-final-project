# Learnings: Note generation and grounding

Owner: Nana   Backup: Opei

## What was done
2026-12-15, N2 tiers a and b (Opei helping Nana). `src/notes/grounding.py` checks each note sentence against the
transcript only (never the gold facts; the V1 evaluator is separate code). Input format N1 must produce:
`{"id": "s3", "section": "subjective", "text": "No chest pain.", "supported_by": [6]}`.
- Tier a: flag a sentence that cites no turn or a turn that does not exist.
- Tier b: inside the cited turns, flag a number that is not there, a drug word (V1 term list) that is not there,
  a word said with the opposite polarity (no/not/none, NegEx-style scope), or a sentence with under 10% of its
  content words there.
- Twi: Twi turns cannot be read, so those sentences are "unverifiable" (a third verdict). Two cheap helps: a
  question is read with the "daabi"/"no" answer to it ("Any fever?" + "Daabi" = no fever), and a question alone is
  never evidence. Reading the English gloss instead is an ORACLE ablation (perfect translation), not the system.

Result (evidence/v4-grounding-planted.md, 47 planted notes, 84 true sentences, perfect transcripts):
- Tier a alone catches only the 10 added sentences (recall 0.213), because the planted notes leave them uncited.
- Tiers a+b: recall 0.894, precision 0.977 if "unverifiable" passes; 26 of 84 true sentences are unverifiable
  (their evidence is Twi). Counting unverifiable as flags: recall 0.957, precision 0.625.
- With the oracle gloss: recall 0.957, precision 0.900, nothing unverifiable. So the Twi gap is a translation gap:
  all 3 missed negation flips cite Twi turns without a "no" answer.
- Stress test (invented sentences cite a plausible turn, as an LLM might): recall falls to 0.809; "Widal test
  positive" citing the malaria-test turn passes (shares "test").
- Misses we know: "Ringer's lactate" and "ipratropium" are not in the term list. False flags: inferred diagnoses
  ("Hypertension, not controlled." from a BP reading), "Type 2", "18-month-old" vs "one and a half years".
- Not tested: ASR transcripts (errors in the turn text), real LLM notes, English answers with "yes".

## How to check it
```
pytest tests/test_grounding.py tests/test_run_v4.py
cd src && python -m evaluation.run_v4 <scripts_dir> <planted_errors.json> --terms <medical_terms.csv> --out ../evidence/v4-grounding-planted.md
```

## Glossary (every technical term in one line)
- grounding: showing which part of the source (here, which transcript turn) a generated sentence comes from.
- tier a / tier b: citation check / content check inside the cited turns (ADR-4).
- unverifiable: no check failed, but some evidence is Twi the checker cannot read.
- coverage: share of the sentence's content words (5-letter stems) found in the cited turns.
- negation scope: the words a "no"/"not" applies to (NegEx idea: trigger word plus a window).
- oracle gloss: the script's English translation of a Twi turn; a perfect translation the real pipeline lacks.
- stress test: invented sentences given a fake but plausible citation.

## How to check it
(exact commands or files)

## Glossary (every technical term in one line)
- term: meaning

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
- Chapman, Bridewell, Hanbury, Cooper & Buchanan (2001), A simple algorithm for identifying negated findings and
  diseases in discharge summaries (NegEx), J Biomed Inform 34(5):301-310: negation trigger + scope idea.
- Maynez, Narayan, Bohnet & McDonald (2020), On Faithfulness and Factuality in Abstractive Summarization, ACL:
  why generated summaries need a check against the source.
- ADR-4 in docs/decisions.md (tiers a and b; the LLM yes/no tier is not built).

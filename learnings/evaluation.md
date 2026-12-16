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

## Glossary (every technical term in one line)
- medical-term recall: of the medical words in the reference, the share the ASR transcribed correctly.
- Zipf frequency: how common a word is in general English, on a 0-8 log scale (wordfreq); below 3.3 = rare, so likely jargon.
- datasets-server: Hugging Face's web API that returns a dataset's rows as JSON, so we can read transcripts without downloading audio.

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

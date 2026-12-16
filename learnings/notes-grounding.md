# Learnings: Note generation and grounding

Owner: Nana   Backup: Opei

## What was done
2026-12-15, N1 code (Opei helping Nana). `src/notes/generate.py` builds one prompt per consultation (fixed SOAP
rules + one fictional worked example + the transcript as `[turn] speaker (language): text`), calls a model through a
one-method interface (`complete(prompt)`), and parses the JSON answer into sentences with `supported_by` turn ids,
the format N2 checks. Backends: `gemini` (REST, key from GEMINI_API_KEY), `transformers` (open model, Colab),
`echo` (tests). Twi turns go in as Twi (direct route); glosses are never sent. Temperature 0; the prompt and its
sha256 are saved with each note. A bad answer is recorded as a failed note, never skipped. Citations to turns that
do not exist are kept (and reported) so N2 can flag them. Not run on a real model yet: ADR-3 must pin the model.

## How to check it
```
pytest tests/test_generate.py
cd src && python -m notes.generate ../data_scripts/consultations/c01.json --backend gemini --model <ADR-3 id> --out-dir ../evidence/n1
```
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

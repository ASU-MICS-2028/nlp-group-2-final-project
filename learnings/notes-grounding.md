# Learnings: Note generation and grounding

Owner: Nana   Backup: Opei

## What was done
- 2026-12-15 (N3 started): fixed the format for the fictional consultation scripts (data_scripts/README.md) and
  drafted the first one, `c01.json` (adult with fever, uncomplicated malaria). Each script holds three things in one
  file: the turns (the "perfect transcript"), the correct SOAP note with the turns behind each sentence, and the key
  facts the note must contain. c01 was drafted with AI help; its Twi and its facts have **not** been checked by a person.
- Each script also lists **traps**: things a note generator could wrongly write. In c01 the doctor asks about
  diarrhoea and the patient never answers, so "no diarrhoea" in a note would be unsupported.
- Proposed ADR-8 (grounding links to turns, not audio time) and ADR-9 (scripts are text; audio for V3 is an open
  team choice), because the sprint cut timestamps (E5) and recordings (T4).

Not done or not tested yet: no validator script with a pytest, and
only 1 of at least 10 scripts exists.

2026-12-15, N1 code (Opei helping Nana). `src/notes/generate.py` builds one prompt per consultation (fixed SOAP
rules + one fictional worked example + the transcript as `[turn] speaker (language): text`), calls a model through a
one-method interface (`complete(prompt)`), and parses the JSON answer into sentences with `supported_by` turn ids,
the format N2 checks. Backends: `gemini` (REST, key from GEMINI_API_KEY), `transformers` (open model, Colab),
`echo` (tests). Twi turns go in as Twi (direct route); glosses are never sent. Temperature 0; the prompt and its
sha256 are saved with each note. A bad answer is recorded as a failed note, never skipped. Citations to turns that
do not exist are kept (and reported) so N2 can flag them. Not run on a real model yet: ADR-3 must pin the model.
2026-12-16, after Nana's review on #15: the prompt now asks for numbers as digits ("four tablets" -> "4 tablets"),
because the gold facts and the evaluator anchor on digits, and the old rule ("keep every number exactly as said")
contradicted the worked example. A blocked or empty Gemini answer (safety filter), a timeout or a network error is
now retried (waits 5, 15, 60 s) and then recorded as a failed note instead of stopping the batch; a bad key or a
wrong model id (HTTP 400/401/403/404) still stops the run, because every script would fail the same way.
Ethics: the gemini route sends transcripts to Google's free tier, which may use inputs to improve its products. That
is acceptable only because every script is fictional; real consultations could not use this route.

## How to check it
- Open `data_scripts/consultations/c01.json` and read the turns, reference note and key facts side by side.
- Run the check command in data_scripts/README.md on it: it prints `ok` when every `supported_by` and `turn_id`
  points to a real turn (ran 2026-12-15: `ok`).
- N1:
```
pytest tests/test_generate.py
cd src && python -m notes.generate ../data_scripts/consultations/c01.json --backend gemini --model <ADR-3 id> --out-dir ../evidence/n1
```

## Glossary (every technical term in one line)
- SOAP note: the standard note layout. Subjective (what the patient says), Objective (what the doctor measures),
  Assessment (diagnosis), Plan (treatment and follow-up).
- Perfect transcript: the exact words of the script, as if speech recognition made no mistakes.
- Key fact (gold fact): one fact the note must contain, e.g. "paracetamol 1 g every 8 hours". Used to score fact recall.
- Grounding: linking each note sentence to the turns that support it.
- Unsupported sentence: a note sentence with no supporting turn. It is flagged for the doctor to check.
- Trap: something planted in a script to test whether the generator invents or mixes up facts.
- Code-switching: mixing two languages in one sentence, e.g. "Menomee paracetamol wɔ fie" (an English drug name in a
  Twi sentence).
- backend: the model behind the one-method interface `complete(prompt)`; gemini, transformers or echo (tests).
- direct route: Twi turns go to the model as Twi; the English glosses are never sent.

## Viva practice (optional; AI may draft questions and answers; add "checked by: <name>" once a human confirms them)
Viva practice: pending.

## Sources used
- docs/architecture.md (interface 4), docs/decisions.md (ADR-4, ADR-8, ADR-9).

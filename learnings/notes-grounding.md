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

- 2026-12-16: script checker `src/notes/scripts.py` with 16 tests (tests/test_scripts.py). It reads each script and
  returns a list of problems in plain words instead of crashing, so a teammate can fix their own file. Opei later
  checked c01's Twi and key facts by hand (review of PR #4, 2026-12-16). Opei's PR #6 has an overlapping test file
  (tests/test_consultations.py); the team still has to choose which one to keep.

Not done or not tested yet: no note generator (N1), no grounding code (N2).

## How to check it
- Open `data_scripts/consultations/c01.json` and read the turns, reference note and key facts side by side.
- Run the checker (command in data_scripts/README.md): it prints `ok` per file, or each problem in plain words.
- `pytest tests/test_scripts.py`; output saved in evidence/n3-check-scripts-pytest.txt.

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

## Viva practice (optional; AI may draft questions and answers; add "checked by: <name>" once a human confirms them)
Viva practice: pending.

## Sources used
- docs/architecture.md (interface 4), docs/decisions.md (ADR-4, ADR-8, ADR-9).

# Learnings: Note generation and grounding

Owner: Nana   Backup: Opei

## What was done
- 2026-12-15 (N3 started): fixed the format for the fictional consultation scripts (data_scripts/README.md) and
  drafted the first one, `c01.json` (adult with fever, uncomplicated malaria). Each script holds three things in one
  file: the turns (the "perfect transcript"), the correct SOAP note with the turns behind each sentence, and the key
  facts the note must contain. c01-c10's Twi and facts were checked by Kobina (Opei) on 2026-12-15, doses against the Ghana STG.
- Each script also lists **traps**: things a note generator could wrongly write. In c01 the doctor asks about
  diarrhoea and the patient never answers, so "no diarrhoea" in a note would be unsupported.
- Proposed ADR-8 (grounding links to turns, not audio time) and ADR-9 (scripts are text; audio for V3 is an open
  team choice), because the sprint cut timestamps (E5) and recordings (T4).

Not done or not tested yet: no validator script with a pytest, and
only 1 of at least 10 scripts exists.
- 2026-12-16: script checker `src/notes/scripts.py` with 16 tests (tests/test_scripts.py). It reads each script and
  returns a list of problems in plain words instead of crashing, so a teammate can fix their own file. Opei later
  checked c01's Twi and key facts by hand (review of PR #4, 2026-12-16). Opei's PR #6 has an overlapping test file
  (tests/test_consultations.py); the team still has to choose which one to keep.

Not done or not tested yet: no note generator (N1), no grounding code (N2).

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
- Stress test (invented sentences cite a plausible turn, as an LLM might): recall falls to 0.809 (0.766 after #19 moved invented sentences into their own SOAP section; re-run 2026-12-17); "Widal test
  positive" citing the malaria-test turn passes (shares "test").
- How we report it (agreed with Nana in review on #14, 2026-12-16; written into the evidence file by run_v4): tier
  a's 0.213 is an artefact of the uncited planted sentences, not a skill; the headline is the stress setting
  (recall 0.766, precision 0.973 on main after #19, and 0.620 if unverifiable counts as a flag); 31% of true sentences get no verdict
  because their turn is Twi; and the 3 missed negation flips are all Twi turns, which the gloss recovers. That last
  point is a fairness finding in the safety layer and goes into the ethics section. With PR #19's planted set
  (invented sentences in their own SOAP section) the stress recall is 0.766.
- Misses we know: "Ringer's lactate" and "ipratropium" are not in the term list. False flags: inferred diagnoses
  ("Hypertension, not controlled." from a BP reading), "Type 2", "18-month-old" vs "one and a half years".
- Not tested: ASR transcripts (errors in the turn text), real LLM notes, English answers with "yes".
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

**V4b (2026-12-18): machine gloss for Twi, and an LLM-as-judge baseline** (src/evaluation/run_v4_llm.py,
evidence/v4-llm-grounding.md). N2 cannot read Twi, so 26 of 84 true sentences were "unverifiable". Gemini
(gemini-4-hydrogen, temperature 0) translated the 39 Twi turns, one call per script, and the same N2 rules ran on
that translation. Result: recall 0.957, precision 0.900, exactly the hand-written gloss's numbers; under stress
0.915 / 0.896. The first run had one extra false flag: Gemini read c03's "Mente sukyerɛ dodo" as "I do not feel the
diabetes too much" where the script meant "I feel very thirsty". The Twi was wrong, not the model: Nana corrected it to
"Mete nsuo kɔm paa" and the re-run gloss is exact. Separately, Gemini as a judge read each note with the Twi
transcript (no glosses, citations ignored) and said supported/unsupported per sentence: recall 1.000 (47/47),
precision 0.922. All 4 false flags are diagnoses the doctor did not say in those words, which N2 also struggles with.
It never changed its answer on the 273 repeats of the same true sentence. Not shown: any of this on ASR-damaged
transcripts or generated notes; 47 errors is small (47/47 still allows ~6% misses). Lesson: a model disagreeing with
our gloss found a mistake in our own Twi, so a disagreement is worth reading, not just counting.

## How to check it
- Open `data_scripts/consultations/c01.json` and read the turns, reference note and key facts side by side.
- Run the check command in data_scripts/README.md on it: it prints `ok` when every `supported_by` and `turn_id`
  points to a real turn (ran 2026-12-15: `ok`).
- N2 and V4:
```
pytest tests/test_grounding.py tests/test_run_v4.py
cd src && python -m evaluation.run_v4 <scripts_dir> <planted_errors.json> --terms <medical_terms.csv> --out ../evidence/v4-grounding-planted.md
- V4b (needs GEMINI_API_KEY in the environment only for `call`; `score` reads the saved answers, no key):
```
pytest tests/test_run_v4_llm.py
cd src && python -m evaluation.run_v4_llm score ../data_scripts/consultations ../data_scripts/consultations/planted/planted_errors.json --terms evaluation/medical_terms.csv --llm-dir ../evidence/v4-llm --out ../evidence/v4-llm-grounding.md
```
- N1:

```
pytest tests/test_generate.py
cd src && python -m notes.generate ../data_scripts/consultations/c01.json --backend gemini --model <ADR-3 id> --out-dir ../evidence/n1
```
pytest tests/test_generate.py
cd src && python -m notes.generate ../data_scripts/consultations/c01.json --backend gemini --model <ADR-3 id> --out-dir ../evidence/n1
```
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
- tier a / tier b: citation check / content check inside the cited turns (ADR-4).
- unverifiable: no check failed, but some evidence is Twi the checker cannot read.
- coverage: share of the sentence's content words (5-letter stems) found in the cited turns.
- negation scope: the words a "no"/"not" applies to (NegEx idea: trigger word plus a window).
- oracle gloss: the script's English translation of a Twi turn; a perfect translation the real pipeline lacks.
- stress test: invented sentences given a fake but plausible citation.
- backend: the model behind the one-method interface `complete(prompt)`; gemini, transformers or echo (tests).
- direct route: Twi turns go to the model as Twi; the English glosses are never sent.
- machine gloss: Gemini's English translation of a Twi turn; the realistic stand-in for the oracle gloss.
- LLM-as-judge: asking a language model whether each sentence is supported by the transcript; here a baseline, not part of N2.

## Viva practice (optional; AI may draft questions and answers; add "checked by: <name>" once a human confirms them)
Viva practice: pending.

## Sources used
- docs/architecture.md (interface 4), docs/decisions.md (ADR-4, ADR-8, ADR-9).
- Chapman, Bridewell, Hanbury, Cooper & Buchanan (2001), A simple algorithm for identifying negated findings and
  diseases in discharge summaries (NegEx), J Biomed Inform 34(5):301-310: negation trigger + scope idea.
- Maynez, Narayan, Bohnet & McDonald (2020), On Faithfulness and Factuality in Abstractive Summarization, ACL:
  why generated summaries need a check against the source.
- ADR-4 in docs/decisions.md (tiers a and b; the LLM yes/no tier is not built).

# AI tools usage

One row per meaningful AI-assisted task, as in Prosit 3.

| Date | Who | Task (PLAN ID) | Tool | What the AI did | What we checked |
|---|---|---|---|---|---|
| 2026-12-15 | Elise | P0.1 | Claude | Drafted the initial docs (README, PLAN, proposal, architecture, ADR proposals, ethics) from the brief, our Prosit 3 repo and a literature search | Team to review in the P0.3 spike; ADRs stay "proposed" until accepted |
| 2026-12-15 | Nana | N3 (and doc upkeep) | Claude | Briefed Nana on the sprint; drafted the script format (data_scripts/README.md) and script c01 (including its Twi turns); proposed ADR-8/ADR-9; noted sprint cuts in architecture, ethics and report §3.2; set N3 and P0.5 to doing in PLAN | Checked c01 parses and all turn references exist (`ok`). NOT yet checked: c01's Twi by a speaker, its key facts by Opei |
| 2026-12-15 | Kobina (Opei) | V1 | Claude | Wrote the V1 metric functions (CER, term/drug/dose recall, note evaluator, flag scores, bootstrap) with 37 hand-worked tests, and the evaluator check on the 10 scripts and 47 planted notes | Hand-worked test values, 37 tests pass (evidence/v1-pytest.txt); evaluator checked on the planted notes (evidence/v1-note-metrics-validation.txt) |
| 2026-12-15 | Kobina (Opei) | V3 / X3 | Claude | Wrote the error injector and its 23 tests; ran it on the 10 scripts (180 damaged transcripts) | Measured WER of every transcript vs target (evidence/x3-injector-check.txt); tests (evidence/x3-injector-pytest.txt) |
| 2026-12-15 | Kobina (Opei) | V3 / X3 | Claude | Wrote the X3 scoring script (fact survival per WER level, note scores per level) with 4 tests; taught the evaluator number words and everyday phrases | Re-ran the evaluator check (same 45/47 and 3/84); survival table with bootstrap CIs in evidence/x3-fact-survival.txt |
| 2026-12-15 | Opei (Kobina) | N3, V4 | Claude | Drafted scripts c02-c10 (Twi included), checked every dose against the Ghana STG 7th ed. 2017, built the planted-error set and its generator | Kobina read all Twi lines and all fact lists and signed twi_checked_by / facts_checked_by; doses carry STG page numbers in `dose_check` |
| 2026-12-15 | Opei (Kobina) | N3, V4 | Claude | Drafted scripts c02-c10 (Twi included), checked every dose against the Ghana STG 7th ed. 2017, built the planted-error set and its generator | Kobina read all Twi lines and all fact lists and signed twi_checked_by / facts_checked_by; doses carry STG page numbers in `dose_check` |
| 2026-12-16 | Kobina (Opei) | V1 | Claude | Changed group_gap to redraw best/worst in every resample (winner's curse, review on #9); clear ValueError when every resample is skipped; 2 tests; noted the c10-wrong_drug blind spot | Whole suite and V1 tests re-run (evidence/v1-pytest.txt: 39 V1 tests pass) |

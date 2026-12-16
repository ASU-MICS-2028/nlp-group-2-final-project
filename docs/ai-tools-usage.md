# AI tools usage

One row per meaningful AI-assisted task, as in Prosit 3.

| Date | Who | Task (PLAN ID) | Tool | What the AI did | What we checked |
|---|---|---|---|---|---|
| 2026-12-15 | Elise | P0.1 | Claude | Drafted the initial docs (README, PLAN, proposal, architecture, ADR proposals, ethics) from the brief, our Prosit 3 repo and a literature search | Team to review in the P0.3 spike; ADRs stay "proposed" until accepted |
| 2026-12-15 | Nana | N3 (and doc upkeep) | Claude | Briefed Nana on the sprint; drafted the script format (data_scripts/README.md) and script c01 (including its Twi turns); proposed ADR-8/ADR-9; noted sprint cuts in architecture, ethics and report §3.2; set N3 and P0.5 to doing in PLAN | Checked c01 parses and all turn references exist (`ok`). NOT yet checked: c01's Twi by a speaker, its key facts by Opei |
| 2026-12-15 | Kobina (Opei) | V3 / X3 | Claude | Wrote the error injector and its 23 tests; ran it on the 10 scripts (180 damaged transcripts) | Measured WER of every transcript vs target (evidence/x3-injector-check.txt); tests (evidence/x3-injector-pytest.txt) |
| 2026-12-15 | Opei (Kobina) | N3, V4 | Claude | Drafted scripts c02-c10 (Twi included), checked every dose against the Ghana STG 7th ed. 2017, built the planted-error set and its generator | Kobina read all Twi lines and all fact lists and signed twi_checked_by / facts_checked_by; doses carry STG page numbers in `dose_check` |
| 2026-12-16 | Kobina (Opei) | V3 / X3 | Claude | Fixed the decimal/punctuation bug Nana found in review on #10; re-ran the injector on c01-c10 | New tests (38.9 survives at 0%, counts as one error when hit; sentence ends kept); re-measured WER of all 180 transcripts (evidence/x3-injector-check.txt, worst 0.0135 off target) |

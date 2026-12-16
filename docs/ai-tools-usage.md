# AI tools usage

One row per meaningful AI-assisted task, as in Prosit 3.

| Date | Who | Task (PLAN ID) | Tool | What the AI did | What we checked |
|---|---|---|---|---|---|
| 2026-12-15 | Elise | P0.1 | Claude | Drafted the initial docs (README, PLAN, proposal, architecture, ADR proposals, ethics) from the brief, our Prosit 3 repo and a literature search | Team to review in the P0.3 spike; ADRs stay "proposed" until accepted |
| 2026-12-15 | Nana | N3 (script checker) | Claude | Wrote src/notes/scripts.py (checks each consultation script and lists problems in plain English) and tests/test_scripts.py (16 tests); ran the whole suite for the first time in this repo | Ran pytest: 96 passed, 10 skipped (evidence/n3-check-scripts-pytest.txt); checker says c01 is ok. Caught and fixed one wrong test the AI wrote |
| 2026-12-15 | Nana | N3 (and doc upkeep) | Claude | Briefed Nana on the sprint; drafted the script format (data_scripts/README.md) and script c01 (including its Twi turns); proposed ADR-8/ADR-9; noted sprint cuts in architecture, ethics and report §3.2; set N3 and P0.5 to doing in PLAN | Checked c01 parses and all turn references exist (`ok`). NOT yet checked: c01's Twi by a speaker, its key facts by Opei |
| 2026-12-15 | Opei (Kobina) | N3, V4 | Claude | Drafted scripts c02-c10 (Twi included), checked every dose against the Ghana STG 7th ed. 2017, built the planted-error set and its generator | Kobina read all Twi lines and all fact lists and signed twi_checked_by / facts_checked_by; doses carry STG page numbers in `dose_check` |
| 2026-12-16 | Nana | N3 (checker fix, #17) | Claude | Fixed the crash Opei found (a non-object item raised AttributeError) and 6 more malformed-input crashes found while checking it; added 11 tests | Each case crashed before the fix (shown in session) and is reported after; 27/27 checker tests, whole suite 119 passed, 9 skipped; checker ok on c01-c10 (evidence/n3-check-scripts-pytest.txt) |

# AI tools usage

One row per meaningful AI-assisted task, as in Prosit 3.

| Date | Who | Task (PLAN ID) | Tool | What the AI did | What we checked |
|---|---|---|---|---|---|
| 2026-12-15 | Elise | P0.1 | Claude | Drafted the initial docs (README, PLAN, proposal, architecture, ADR proposals, ethics) from the brief, our Prosit 3 repo and a literature search | Team to review in the P0.3 spike; ADRs stay "proposed" until accepted |
| 2026-12-15 | Nana | N3 (and doc upkeep) | Claude | Briefed Nana on the sprint; drafted the script format (data_scripts/README.md) and script c01 (including its Twi turns); proposed ADR-8/ADR-9; noted sprint cuts in architecture, ethics and report §3.2; set N3 and P0.5 to doing in PLAN | Checked c01 parses and all turn references exist (`ok`). NOT yet checked: c01's Twi by a speaker, its key facts by Opei |
| 2026-12-16 | Opei (helping Nana) | I4 | Claude | Wrote the results website, its data builder from evidence files, tests and the Pages workflow | Tests pass (evidence/i4-pytest.txt); screenshots at desktop light/dark and mobile checked by eye; every number traced to an evidence file |
| 2026-12-15 | Opei (Kobina) | V1 | Claude | Built the medical term list: mined AfriSpeech clinical transcripts, wrote the rebuild scripts and pytest; wrote the common-Ghana terms from memory | Kobina checked the common-Ghana terms; scripts re-run and reproduce the list exactly; 4 new tests pass |
| 2026-12-15 | Opei (Kobina) | N3, V4 | Claude | Drafted scripts c02-c10 (Twi included), checked every dose against the Ghana STG 7th ed. 2017, built the planted-error set and its generator | Kobina read all Twi lines and all fact lists and signed twi_checked_by / facts_checked_by; doses carry STG page numbers in `dose_check` |
| 2026-12-16 | Kobina (Opei) | I4 | Claude | Rebuilt site data from the re-run X3 evidence; grounding chart labels the stress test as the headline and says why "citations only" looks good (review on #14) | Screenshot of the chart checked for clipped labels; whole suite 97 passed, 1 skipped |
| 2026-12-16 | Kobina (Opei) | I4 | Claude | Turned the results page into a 5-page project site (home tiles, how it works, explorer of 57 checked notes, results, data/ethics/team); examples.json from the PR #14 grounding code | Screenshots of every page (desktop light, phone dark, phone menu), no console errors; new test that every page links every other and its scripts exist; whole suite 98 passed, 1 skipped |

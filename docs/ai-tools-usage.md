# AI tools usage

One row per meaningful AI-assisted task, as in Prosit 3.

| Date | Who | Task (PLAN ID) | Tool | What the AI did | What we checked |
|---|---|---|---|---|---|
| 2026-12-15 | Elise | P0.1 | Claude | Drafted the initial docs (README, PLAN, proposal, architecture, ADR proposals, ethics) from the brief, our Prosit 3 repo and a literature search | Team to review in the P0.3 spike; ADRs stay "proposed" until accepted |
| 2026-12-16 | Opei (helping Perfect) | E1 | Claude | Indexed AfriSpeech-200 test and train (text only) through the dataset viewer API and wrote the seeded test-set builder | Tests pass (evidence/e1-pytest.txt); counts and fingerprint come from the command in evidence/e1-test-set-counts.md; one train row (51701) could not be read, noted there |

# PLAN (the ONLY place for phases, tasks, owners, blockers and status)

Status values: todo | doing | blocked | done. Stage: **Phase 0 (planning)**. Started 2026-12-15.
Submission deadline: **TBD, fill in from Canvas**. Week numbers below count from the start date; shift them once the
deadline is known.

## Roles (owner / backup) — proposed 2026-12-15, team to confirm

Based on Prosit 3 roles (Data: Elise, Models: Perfect, Evaluation: Opei, Demo + integrator: Nana).

| Area | Owner | Backup | Why this person |
|---|---|---|---|
| English ASR + accent fairness | Perfect | Opei | Ran all Prosit 3 model work (Whisper, RNN baseline) |
| Twi data + Twi ASR | Elise | Perfect | Owned Prosit 3 data (subset, duplicates check) |
| Notes + grounding + demo | Nana | Opei | Owned the Prosit 3 demo and report integration |
| Evaluation + ethics numbers | Opei | Nana | Built the Prosit 3 WER code and per-accent report tool |
| Report integrator (checks every claim against evidence) | Nana (Elise checks Nana's own numbers) | | |
| Final repo check sign-off | Elise | | |

**Open question for the team:** the Twi work needs at least one fluent Twi speaker to check transcripts and recruit
volunteers. If Elise is not that person, swap the Twi row with whoever is, before Phase 2 starts.

Rotation rule (kept from Prosit 3): everyone runs the whole pipeline once on 5 consultations and writes one report
paragraph about a stage they don't own.

Cover rule (kept from Prosit 3): if someone can't work, their backup covers. Add a dated cover note here, keep the
absent person's name in brackets on their rows, and write "(X covering Y)" in the PR title. How we work together:
[docs/team-workflow.md](docs/team-workflow.md).

Cover notes: none yet.

## Phases at a glance

| Phase | Goal | Main owner | Weeks | Depends on |
|---|---|---|---|---|
| 0. Setup and decisions | Repo, roles, key decisions, ethics check | all | 1 | none |
| 1. English ASR | Finish what Prosit 3 left: fine-tune, wider test set, per-accent results | Perfect | 1–3 | 0 |
| 2. Twi ASR | A working Twi recogniser and a small bilingual test set | Elise | 1–4 | 0 (recording needs P0.4) |
| 3. Notes and grounding | SOAP note generator that links every sentence back to the audio | Nana | 2–4 | 0 (works on scripts before ASR is ready) |
| 4. Integration and demo | One pipeline and a demo: audio in, flagged note out | Nana | 4–5 | 1, 2, 3 |
| 5. Evaluation and ethics | All experiments, tables, fairness gaps, error propagation | Opei | 3–6 | 1, 2, 3 (4 for end-to-end runs) |
| 6. Report and presentation | 4–7 page report with the required sections; slides | Nana + all | 5–7 | 5 |

Phases 1, 2 and 3 run **in parallel**, each against fallback inputs until the others are ready.

---

## Phase 0 — Setup and decisions (week 1)

| ID | Task | Owner | Blocked-by | Done-when | Status |
|---|---|---|---|---|---|
| P0.1 | Repo created, docs added, branch protection on `main` | Elise | none | this file merged | doing |
| P0.2 | Team confirms roles (table above), including who speaks Twi | all | none | names confirmed in this file | todo |
| P0.3 | Decision spike (2 h max): ADR-1 to ADR-5 in docs/decisions.md | all | none | 5 ADRs marked accepted | todo |
| P0.4 | Ethics check: ask the lecturer whether recording volunteers needs Ashesi ethics approval; prepare consent form | Elise | none | written answer saved in docs/ethics-and-data.md | todo |
| P0.5 | Carry over Prosit 3 code we reuse (WER, manifest, demo, Whisper adapter) with a link back | Opei | P0.1 | tests pass in the new repo | todo |
| P0.6 | Literature review starter: read and log the core papers in knowledge/reading-list.md | all (2 papers each) | none | each paper has a "read by" name | todo |
| P0.7 | Report skeleton on day 1: report/outline.md + one file per section with TBD slots | Nana | none | files exist, owners named | done (2026-12-15, AI draft; Nana to review) |
| P0.8 | Request dataset access early (AfriSpeech-200 already used; UGSpeechData; check terms), with a fallback source | Elise | none | access confirmed or fallback named in learnings/twi-asr.md | todo |
| P0.9 | Everyone checks `git config user.name` and SSH key before the first push (Prosit 3 lesson) | all | none | each person's first PR merged | todo |

## Phase 1 — English ASR and accent fairness (weeks 1–3) · Perfect

Prosit 3 measured zero-shot Whisper-small (WER 0.3065 on 20 clinical clips, **one accent**). Fine-tuning (C2) and the
per-accent comparison (C1) were not finished. This phase finishes them.

| ID | Task | Owner | Blocked-by | Done-when | Status |
|---|---|---|---|---|---|
| E1 | Wider English test set: several accents, clinical + general, plus a set of **held-out accents** never used in training | Perfect (Opei reviews) | P0.3 | manifest script reproduces it from a seed; counts per accent in evidence/ | todo |
| E2 | Zero-shot baseline on the wider test set (reuse Prosit 3 adapter) | Perfect | E1 | row in experiments/log.md; per-accent table | todo |
| E3 | Fine-tune Whisper-small with LoRA on the AfriSpeech clinical train split (Colab T4) | Perfect | E1 | WER change measured on the same test set; model on Hugging Face | todo |
| E4 | Accent-balanced training variant (rare accents sampled more) | Perfect | E3 | WER on held-out accents compared with E3 | todo (Should) |
| E5 | Word-level timestamps from the English ASR (needed for grounding) | Perfect | E3 | timestamps saved for 5 test clips and checked by ear | todo |

## Phase 2 — Twi data and Twi ASR (weeks 1–4) · Elise

| ID | Task | Owner | Blocked-by | Done-when | Status |
|---|---|---|---|---|---|
| T1 | Twi training data: script to pull an Akan subset from UGSpeechData (no audio committed) | Elise | P0.3 | script + data card summary in evidence/ | todo |
| T2 | Zero-shot Twi baselines on a small Twi test set (candidates in ADR-2) | Elise | T1 | WER/CER per candidate in experiments/log.md | todo |
| T3 | Fine-tune the best candidate on the Akan subset (Colab T4, small subset first) | Elise (Perfect backup) | T2 | WER/CER change measured; model on Hugging Face | todo |
| T4 | Record the bilingual test set: volunteers read the patient turns of our fictional scripts (N3) in Twi; doctor turns in English | Elise + Twi speaker | P0.4, N3 | consented recordings stored off-repo; manifest in repo | todo |
| T5 | Evaluate Twi ASR on T4, including English medical words said inside Twi sentences (code-switching) | Elise (Opei reviews) | T3, T4 | per-language and code-switch error table | todo |

## Phase 3 — Notes and grounding (weeks 2–4) · Nana

| ID | Task | Owner | Blocked-by | Done-when | Status |
|---|---|---|---|---|---|
| N1 | Note generator: transcript in, SOAP note out, fixed template (model choice in ADR-3) | Nana | P0.3 | works on 3 scripts; output saved in evidence/ | todo |
| N2 | Grounding check: link each note sentence to the turns and timestamps that support it; flag sentences with no support | Nana | N1 | pytest with a planted invented sentence that gets flagged | todo |
| N3 | **20 fictional consultation scripts** (doctor in English, patient in Twi/English) + a reference SOAP note + a list of key facts per script | Nana + Twi speaker (Opei reviews facts) | none (start day 1) | 20 scripts in `data_scripts/consultations/` | todo |
| N4 | Twi route comparison: translate Twi turns to English first, vs give the Twi transcript directly to the note generator | Nana | N1, T3 | both routes scored on the same scripts | todo (Should) |

## Phase 4 — Integration and demo (weeks 4–5) · Nana

| ID | Task | Owner | Blocked-by | Done-when | Status |
|---|---|---|---|---|---|
| I1 | One pipeline command: consultation audio + turn list (speaker, language) → transcript → note → flags | Nana (Opei backup) | E3, T3, N2 | runs end to end on 3 recorded consultations | todo |
| I2 | Demo: extend the Prosit 3 Gradio app to show the note with flagged sentences and click-to-hear audio | Nana | I1 | screenshot + short screen recording in evidence/ | todo (Should) |
| I3 | Automatic language detection per turn instead of a given turn list | Nana | I1 | accuracy on T4 turns | todo (Could) |

## Phase 5 — Evaluation and ethics (weeks 3–6) · Opei

| ID | Task | Owner | Blocked-by | Done-when | Status |
|---|---|---|---|---|---|
| V1 | Metrics code with pytest: WER/CER (from Prosit 3), medical-term recall, accent gap, note fact recall/precision, unsupported-sentence rate | Opei | P0.5 | tests pass on hand-worked examples | todo |
| V2 | Fairness table: per-accent and English-vs-Twi error rates, held-out accents, best-worst gap, with bootstrap confidence intervals | Opei | E2–E4, T5 | table + plot in evidence/ | todo |
| V3 | Error propagation: notes from **perfect** transcripts vs from **ASR** transcripts, same 20 scripts | Opei | N1, I1 | fact recall and invented-sentence counts for both | todo |
| V4 | Grounding check quality: plant known invented sentences; measure how many are caught and how many true sentences are wrongly flagged | Opei + Nana | N2 | precision/recall of the flag | todo |
| V5 | Ethics analysis with our own numbers (fairness gaps, invented-sentence rate) plus NLP ethics literature | Opei (all contribute) | V2, V3 | report section drafted | todo |

## Phase 6 — Report and presentation (weeks 5–7) · Nana (integrator)

Final project report: **4–7 pages** (excluding references and images), GitHub link on page 1, and these clearly
marked sections, as the brief requires.

| ID | Report section (brief's weight) | Owner | Blocked-by | Done-when | Status |
|---|---|---|---|---|---|
| R1 | Problem identification (10%) | Elise | P0.6 | drafted, every claim cited | todo |
| R2 | Literature review (15%) | all, split by area | P0.6 | drafted, reputable and current sources | todo |
| R3 | Solution and evaluation (50%) | each owner writes their part; Opei joins results | Phase 5 | every number links to evidence | todo |
| R4 | Ethical analysis (10%) | Opei | V5 | drafted | todo |
| R5 | Each member's contribution | all | none | one paragraph each | todo |
| R6 | Integrator checks (every claim vs evidence), writing quality (10%) | Nana (Elise checks Nana's sections) | R1–R5 | report/integrator-checks.md all fixed | todo |
| R7 | Slides and presentation | Nana + all | R3 | deck in slides/ | todo |
| R8 | Code organisation check (5%): README current, tests pass, no secrets | Elise, second person signs off | all | note in this table | todo |

## Cut order if time runs short (cut from the bottom first)

1. I3 automatic language detection
2. I2 demo extras (keep a plain demo)
3. N4 Twi route comparison (keep one route)
4. E4 accent-balanced variant (keep the held-out accent measurement from E2/E3)

Never cut: E3, T3, N2, V2, V3. They carry the three research questions.

## Deliverables checklist
| Item | Owner | Proof file | Status |
|---|---|---|---|
| Code on GitHub, organised (rubric 5%) | Elise | repo URL in README; R8 sign-off | todo |
| GitHub link on page 1 of the report | Nana | report PDF | todo |
| Report 4–7 pages, required sections clearly marked | Nana | report PDF | todo |
| Problem identification (10%) | Elise | report/sections/01-problem.md | todo |
| Literature review (15%) | all | report/sections/02-literature.md | todo |
| Solution and evaluation (50%) | all | report/sections/03-solution-evaluation.md + evidence/ | todo |
| Ethical analysis (10%) | Opei | report/sections/04-ethics.md | todo |
| Each member's contribution | all | report/sections/05-contributions.md | todo |
| Writing quality (10%) | Nana (integrator) | report/integrator-checks.md all fixed | todo |
| Report uploaded to Canvas | Nana | Canvas receipt screenshot in evidence/ | todo |
| Presentation / viva prep (if required; ask the lecturer) | each | learnings/<area>.md | todo |
| Final repo check (no secrets, README and PLAN current) | Elise, second person signs off | note in this table | todo |

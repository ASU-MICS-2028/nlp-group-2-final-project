# PLAN (the ONLY place for phases, tasks, owners, blockers and status)

Status values: todo | doing | blocked | done | cut. Stage: **final sprint**. Started 2026-12-15.
Submission deadline: **morning of Fri 18 Dec 2026** (time: confirm on Canvas). The old 7-week phases were wrong and
were replaced on 2026-12-15 by the day-by-day schedule below. Phase tables further down keep their task IDs; the
"Weeks" columns and headings are **superseded** by the schedule.

## Sprint schedule (reset 2026-12-15 night)

Priorities: **Must** = needed for the three research questions and the rubric. **Should** = only if the Must row of
that day is done. **Cut** = dropped for the 2-day sprint (kept in the tables as `cut`, not deleted).

| Day | Must | Should |
|---|---|---|
| Tue 15 Dec (night) | Branch + this reset; confirm roles and the proposed idea; ask whoever opens UGSpeechData to read its page and licence (T1); E1 test set with gold facts started; E2 zero-shot run started | |
| Wed 16 Dec | **Morning go/no-go on Twi data (T1).** E1 done; E2 done; E3 one LoRA fine-tune; N1 notes from transcripts; N2 basic grounding flag; N3 shrunk to the scripts we can use (see below) | V1 metrics code; T2/T3 Twi if data is downloadable |
| Thu 17 Dec | V2 evaluation table; V3 error propagation (reduced); V5/R4 ethics; R1-R3, R5 drafts; R6 integrator checks; R8 repo check | Per-accent split and English vs Twi table |
| Fri 18 Dec (morning) | Report PDF with GitHub link on page 1, upload to Canvas | |

**How and why, day by day:** [docs/sprint-plan.md](docs/sprint-plan.md) (proposed 2026-12-15 by Opei, team to
confirm under P0.2). It holds no status; status stays in this file.

**Twi fallback:** if UGSpeechData is not downloadable (and its licence not read) by the morning of Wed 16 Dec, we
fine-tune English only, report Twi zero-shot, and say so in the report.

**Cut for the sprint:** I3 language auto-detection, N4 translate-first Twi route, E4 accent-balanced training, I2 demo
extras, T4 volunteer recordings (also removes the recording-consent blocker for the sprint; P0.4 stays open, see below).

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

**Twi speakers (updated 2026-12-15):** everyone on the team speaks Twi, so no role swap is needed. (Relayed by
Perfect, not in writing.)

**Idea status:** the idea "speech to faithful clinical note, Whisper-small zero-shot vs LoRA fine-tuned, note
generated from the transcript only" is **proposed, team to confirm** (P0.2).

Rotation rule (kept from Prosit 3): everyone runs the whole pipeline once on 5 consultations and writes one report
paragraph about a stage they don't own.

Help rule (sprint, 2026-12-15): anyone may work on anyone's task. The owner answers for it and reviews it; the
helper says so in the team chat first and writes "(X helping Y)" in the PR title. Details: docs/sprint-plan.md.

Cover rule (kept from Prosit 3): if someone can't work, their backup covers. Add a dated cover note here, keep the
absent person's name in brackets on their rows, and write "(X covering Y)" in the PR title. How we work together:
[docs/team-workflow.md](docs/team-workflow.md).

Cover notes: 2026-12-17 (Perfect covering Elise): Elise has not been reachable since the morning and #27 (T2) has had no push since 06:33, so Perfect runs T2 on the T1 test set from branch `t2-twi-covering-elise`, reusing Elise's `mms_model.py` (#27). If Elise comes back, tell Perfect before starting T2 again. 2026-12-18: Opei ran T2 and T3 on Colab (evidence/t2-t3-twi-asr.txt) and Elise is back, so Perfect's cover ended; the T2 branch is not needed.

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
| P0.1 | Repo created, docs added, branch protection on `main` | Elise | none | this file merged | doing (2026-12-17: repo, docs and sprint reset merged (#1); branch protection on `main` is NOT on, GitHub says "Branch not protected") |
| P0.2 | Team confirms roles (table above) and the proposed idea (who speaks Twi is settled: everyone) | all | none | names confirmed in this file | todo |
| P0.3 | Decision spike (2 h max): ADR-1 to ADR-5 in docs/decisions.md | all | none | 5 ADRs marked accepted | todo |
| P0.4 | Recording-consent question: does recording volunteers need ethics approval, and a consent form? (Lecturer approval of the *topic* is no longer needed, relayed by Perfect, not in writing.) Still open; only matters if we record anyone (T4 is cut for the sprint) | Elise | none | written answer saved in docs/ethics-and-data.md, or a note that we recorded nobody | done (2026-12-16: we recorded nobody, ADR-9 option 2; note in docs/ethics-and-data.md) |
| P0.5 | Carry over Prosit 3 code we reuse (WER, manifest, demo, Whisper adapter) with a link back | Opei | P0.1 | tests pass in the new repo | done (2026-12-15): tests pass (evidence/p0.5-pytest.txt from #2; Opei's re-run on Linux with ffmpeg: 89 passed, 1 skipped for gradio); each copied file's first line links back to Prosit 3; README map lists every carried-over folder |
| P0.6 | Literature review starter: read and log the core papers in knowledge/reading-list.md | all (2 papers each) | none | each paper has a "read by" name | todo |
| P0.7 | Report skeleton on day 1: report/outline.md + one file per section with TBD slots | Nana | none | files exist, owners named | done (2026-12-15; outline, page budgets and owners reviewed by Nana 2026-12-17) |
| P0.8 | Request dataset access early (AfriSpeech-200 already used; UGSpeechData; check terms), with a fallback source. Feasibility notes: evidence/f0-feasibility-checks.md (web-search summaries only, unverified). Someone opens the UGSpeechData page, reads the licence, then adds it to evidence/DATA-LICENCE.md and signs the feasibility file | Elise | none | licence recorded or Twi fallback chosen by the morning of 16 Dec | done (#3: licence in evidence/DATA-LICENCE.md, we follow the stricter CC BY-NC-ND 4.0; #21: download checked, Twi GO) |
| P0.9 | Everyone checks `git config user.name` and SSH key before the first push (Prosit 3 lesson) | all | none | each person's first PR merged | done (2026-12-18): every member has a merged PR (e.g. Elise #21, Perfect #22, Nana #25, Opei #5) |

## Phase 1 — English ASR and accent fairness (weeks 1–3) · Perfect

Prosit 3 measured zero-shot Whisper-small (WER 0.3065 on 20 clinical clips, **one accent**). Fine-tuning (C2) and the
per-accent comparison (C1) were not finished. This phase finishes them.

| ID | Task | Owner | Blocked-by | Done-when | Status |
|---|---|---|---|---|---|
| E1 | Wider English test set: several accents, clinical + general, plus a set of **held-out accents** never used in training | Perfect (Opei reviews) | P0.3 | manifest script reproduces it from a seed; counts per accent in evidence/ | done (Opei helping Perfect): `src/manifest/make_test_set.py` + `server_index.py`, evidence/e1-test-set-counts.md (640 clips, fingerprint 736a43bc49a91110), evidence/e1-pytest.txt. This is the E1 set; an earlier 205-clip dev-split set (PR #22) is kept as a pilot |
| E2 | Zero-shot baseline on the wider test set (reuse Prosit 3 adapter) | Perfect | E1 | row in experiments/log.md; per-accent table | done (2026-12-17: 640 clips, WER 0.4340; experiments/log.md E2 second row) |
| E3 | Fine-tune Whisper-small with LoRA on the AfriSpeech clinical train split (Colab T4) | Perfect | E1 | WER change measured on the same test set; model on Hugging Face | done (2026-12-17: trained and scored on the 640 clips: accents trained on better, held-out worse, log E3 second row; model public at https://huggingface.co/pea257/whisper-small-lora-afrispeech-clinical, checked: not private, 8 files) |
| E4 | Accent-balanced training variant (rare accents sampled more) | Perfect | E3 | WER on held-out accents compared with E3 | cut |
| E5 | Word-level timestamps from the English ASR (needed for grounding) | Perfect | E3 | timestamps saved for 5 test clips and checked by ear | cut (the sprint flag links to transcript turns, not audio time) |

## Phase 2 — Twi data and Twi ASR (weeks 1–4) · Elise

| ID | Task | Owner | Blocked-by | Done-when | Status |
|---|---|---|---|---|---|
| T1 | Twi training data: script to pull an Akan subset from UGSpeechData (no audio committed) | Elise | P0.3 | script + data card summary in evidence/ | done (2026-12-17): data card evidence/t1-akan-data-card.md (#21); `src/asr_twi/extract_akan_zip.py` (the zip is damaged, `unzip` skipped 2,731 clips) and `src/asr_twi/make_akan_manifest.py` (split by speaker, seed 42: train 15,742 clips / 612 speakers, test 500 clips / 82 speakers, 0 shared); run log evidence/t1-akan-extract-and-manifest.txt; tests evidence/t1-pytest.txt |
| T2 | Zero-shot Twi baselines on a small Twi test set (candidates in ADR-2) | Elise | T1 | WER/CER per candidate in experiments/log.md | done (2026-12-18, run by Opei on Colab T4 while covering): on the 500-clip T1 test set, MMS-1b-all + Akan adapter WER 0.5865 [0.5608, 0.6132], CER 0.2047; Whisper-small WER 6.6171 (no Twi; a floor). Log rows T2-mms, T2-whisper; evidence/t2-t3-twi-asr.txt; notebook notebooks/t2_t3_twi_asr.ipynb |
| T3 | Fine-tune the best candidate on the Akan subset (Colab T4, small subset first) | Elise (Perfect backup) | T2 | WER/CER change measured; model on Hugging Face | done except Hugging Face (2026-12-18, run by Opei): MMS adapter fine-tuned on 4,000 train clips, 2 epochs; test WER 0.5865 -> 0.4493 [0.4168, 0.4858], CER 0.2047 -> 0.1513, both drops significant. One seed. Adapter kept in Opei's Drive, not uploaded (licence of the training data to check first). Log row T3 |
| T4 | Record the bilingual test set: volunteers read the patient turns of our fictional scripts (N3) in Twi; doctor turns in English | Elise + Twi speaker | P0.4, N3 | consented recordings stored off-repo; manifest in repo | cut (sprint; needs P0.4) |
| T5 | Evaluate Twi ASR on T4, including English medical words said inside Twi sentences (code-switching) | Elise (Opei reviews) | T3, T4 | per-language and code-switch error table | cut (needs T4 recordings; Twi WER/CER comes from T2/T3) |

## Phase 3 — Notes and grounding (weeks 2–4) · Nana

| ID | Task | Owner | Blocked-by | Done-when | Status |
|---|---|---|---|---|---|
| N1 | Note generator: transcript in, SOAP note out, fixed template (model choice in ADR-3) | Nana | P0.3 | works on 3 scripts; output saved in evidence/ | done (2026-12-17; Opei helping Nana): code + tests (`src/notes/generate.py`, evidence/n1-pytest.txt); quick test on c01/c04 passed for both ADR-12 models; 220 real notes with gemini-4-hydrogen (ADR-12), 0 failed, evidence/n1-notes/ (plus 180 from the pilot-anchored run) |
| N2 | Grounding check: link each note sentence to the transcript turns that support it (no audio timestamps, E5 is cut); flag sentences with no support | Nana | N1 | pytest with a planted invented sentence that gets flagged | done (Opei helping Nana): `src/notes/grounding.py`, tests/test_grounding.py, evidence/n2-pytest.txt. Built on the planted notes as a stand-in for N1 output; N1 must give each sentence `supported_by` turn ids |
| N3 | Fictional consultation scripts (doctor in English, patient in Twi/English) + reference SOAP note + **gold key facts** per script. Sprint size: as many as fit on 16 Dec (target 20, minimum 10; say the real count in the report) | Nana + Twi speaker (Opei reviews facts) | none | scripts in `data_scripts/consultations/` | done (2026-12-17): 10 scripts (c01-c10) of the target 20, the agreed minimum; checker passes on all 10 (evidence/n3-check-scripts-pytest.txt). 2026-12-15: format guide in data_scripts/README.md; c01-c10 Twi and facts checked by Kobina (Opei) 2026-12-15, doses against the Ghana STG (`dose_check` in each script); 2026-12-16: invented sentences in the planted set now sit in their own SOAP section (was always "plan") |
| N4 | Twi route comparison: translate Twi turns to English first, vs give the Twi transcript directly to the note generator | Nana | N1, T3 | both routes scored on the same scripts | cut |

## Phase 4 — Integration and demo (weeks 4–5) · Nana

| ID | Task | Owner | Blocked-by | Done-when | Status |
|---|---|---|---|---|---|
| I1 | One pipeline command: consultation audio + turn list (speaker, language) → transcript → note → flags | Nana (Opei backup) | E3, T3, N2 | runs end to end on 3 consultations. Input: transcripts (perfect or injected, ADR-9); the speech step is shown on real AfriSpeech / UGSpeechData clips | cut as a single command (2026-12-18, Opei, agreed with Kobina): the web app (I4) runs transcript → Gemini note → grounding flags end to end, and its Record button adds the speech step; the ASR runs (E2, E3, T2, T3) are separate notebooks/scripts, not one command |
| I2 | Demo: extend the Prosit 3 Gradio app to show the note with flagged sentences and click-to-hear audio | Nana | I1 | screenshot + short screen recording in evidence/ | cut |
| I3 | Automatic language detection per turn instead of a given turn list | Nana | I1 | accuracy on T4 turns | cut |
| I4 | Project web app: pages + FastAPI backend in `app/` on Vercel (numbers generated from evidence/; live grounding check, error injector, Gemini note and a Record button (Gemini speech-to-text) on the Try it page) (ADR-11, ADR-13) | Nana (Opei helping) | V-results as they land; Gemini note needs N1 + ADR-3 model id | app tests pass, deployed URL on page 1 of the report | done (2026-12-17): live at https://nlp-group-2-final-project.vercel.app/ (Vercel Hobby, Root Directory `app`, ADR-13); health, 6 pages, grounding check, injector, abuse guard and one real c01 note (gemini-4-hydrogen, 6.8 s, 8 supported / 0 flagged / 4 unverifiable) checked, evidence/i4-live-check.md; Record button not tested on the live site. Redesign 2026-12-17 (Opei helping): pages rebuilt to the team design kit, live sound meter and clock while recording, red wavy underline replaced; checked locally at 1440 and 390 px, not yet on the live site |

## Phase 5 — Evaluation and ethics (weeks 3–6) · Opei

| ID | Task | Owner | Blocked-by | Done-when | Status |
|---|---|---|---|---|---|
| V1 | Metrics code with pytest: WER/CER (from Prosit 3), medical-term recall, accent gap, note fact recall/precision, unsupported-sentence rate | Opei | P0.5 | tests pass on hand-worked examples | done (2026-12-15: CER, term/drug/dose recall, note fact recall + unsupported sentences, flag P/R/F1, bootstrap CI, paired test, group gap; 39 hand-worked tests pass, evidence/v1-pytest.txt; evaluator check evidence/v1-note-metrics-validation.txt. term list PR #5 merged 2026-12-16; 2026-12-17: done; used by V2-V4 on main) |
| V2 | Fairness table: per-accent and English-vs-Twi error rates, held-out accents, best-worst gap, with bootstrap confidence intervals | Opei | E2, E3, T2 (and T3 unless the Twi fallback is used) | table + plot in evidence/ | done (2026-12-15: table tool ready, evaluation/fairness.py: per-group WER, CER, drug recall with 95% CIs, best-to-worst gap, seen vs held-out, paired test between two runs; dry run on Prosit 3 data reproduces 0.3065 and 1.0217, evidence/v2-fairness-dryrun-prosit3.md; waits for E2/E3 output; 2026-12-17: table on the 640-clip E2/E3 runs with speaker-level intervals, evidence/v2-fairness.md: held-out 0.52 vs seen 0.38 zero-shot; LoRA helps Ghana -0.107 [-0.140, -0.071] but widens the gap 0.19 -> 0.40; per-accent clip-level table on the same runs by Perfect, evidence/v2-fairness-640.md; Twi ASR row waits for T2; 2026-12-17: done for English: Table 3 + Figure 2 (report/figures/fig2-fairness.png) in §3.6; Twi row added when T2 lands) |
| V3 | Error propagation: notes from **perfect** transcripts vs from **ASR** transcripts, same 20 scripts (ASR transcripts = injected errors, read at the WERs measured in E2/T2, ADR-9) | Opei | N1, I1 | fact recall and invented-sentence counts for both, plus a hand check of the V1 evaluator on 20 LLM note sentences (agreement in evidence/) | done (2026-12-15: error injector for the WER curve, X3 in docs/sprint-plan.md: 10 scripts x 6 levels x 3 seeds, measured WER within 0.014 of target, evidence/x3-injector-check.txt; decimals and punctuation kept for the note generator after review on #10; fact survival in the damaged transcripts measured, evidence/x3-fact-survival.txt; scoring of notes per level ready (evaluation.run_x3), waits for N1 notes; 2026-12-17: re-run with the error mix measured on the 640-clip E2/E3 runs and their WERs 0.43/0.45 as levels, survival 0.46 [0.41, 0.53] at E2's WER, evidence/x3-fact-survival-measured-mix.txt; 2026-12-17: notes anchored on the 640-clip WERs scored, fact recall 0.76 clean vs 0.63 [0.58, 0.68] at E2's 0.43 and 0.62 [0.55, 0.68] at E3's 0.45, evidence/n1-llm-notes-scored.txt; hand check of 20 sentences (reviewed and corrected by Nana 2026-12-17, evidence/v3-handcheck.md): 16 true, 3 partly, 1 wrong, 0 invented; 11 of 11 N2 flags in the sample were true sentences; 2026-12-17: done; numbers in §3.6 Table 4 and §4) |
| V4 | Grounding check quality: plant known invented sentences; measure how many are caught and how many true sentences are wrongly flagged | Opei + Nana | N2 | precision/recall of the flag | done (planted notes done (evidence/v4-grounding-planted.md); 2026-12-17: run on 220 N1 notes, N2 flags 2.7% of sentences on clean notes and 10.1% at E2's WER 0.43, evidence/n1-llm-notes-scored.txt; in the 20-sentence check all 11 N2 flags were true sentences (garbled drug names/numbers, a negation false alarm), so N2's precision/recall is reported from the planted set only; 2026-12-17: re-run on main after #19 (invented sentences in their own SOAP section): stress recall 0.766 (36/47), precision 0.973, supersedes 0.809; report, Table 2, website data and learnings updated; evidence/v4-grounding-planted.md; 2026-12-18 V4b: Gemini gloss of Twi turns gives recall 0.957 / precision 0.900, the same as the oracle gloss (stress 0.915 / 0.896), LLM-as-judge baseline recall 1.000 / precision 0.922 (after Nana's c03 Twi fix, re-run for c03); evidence/v4-llm-grounding.md, §3.5 Table 3) |
| V5 | Ethics analysis with our own numbers (fairness gaps, invented-sentence rate) plus NLP ethics literature | Opei (all contribute) | V2, V3 | report section drafted | done (2026-12-15: R4 draft 1 in report/sections/04-ethics.md, 4 sources checked; slots for V2, X3-X5 numbers; 2026-12-17: §4 draft 2, all slots filled except the Twi WER (T2)) |

## Phase 6 — Report and presentation (weeks 5–7) · Nana (integrator)

Final project report: **4–7 pages** (excluding references and images), GitHub link on page 1, and these clearly
marked sections, as the brief requires.

| ID | Report section (brief's weight) | Owner | Blocked-by | Done-when | Status |
|---|---|---|---|---|---|
| R1 | Problem identification (10%) | Elise | P0.6 | drafted, every claim cited | done (2026-12-18, tidied by Perfect: drafted in report/sections/01-problem.md, AI draft; no *(check)* marker is left in the text, checked by: nobody yet; Elise to confirm) |
| R2 | Literature review (15%) | all, split by area | P0.6 | drafted, reputable and current sources | done (2026-12-18, tidied by Perfect: all four subsections and "The gap we fill" have text, sources are abstract-checked not read in full, checked by: nobody yet; history: Ghanaian-language speech subsection drafted by Elise with AI; other three subsections and "The gap we fill" still empty) 2026-12-18 (Opei): "African-accented clinical ASR", "Fairness in speech technology" and "The gap we fill" drafted from reading-list sources; all four subsections now have text; trimmed for the page limit. | 
| R3 | Solution and evaluation (50%) | each owner writes their part; Opei joins results | Phase 5 | every number links to evidence | done (2026-12-18, tidied by Perfect: §3.1-3.7 all drafted; Perfect re-checked the numbers in §3.3-3.7 and the abstract against evidence/ in a read-through; Nana's pass 1 is R6; history: 3.6 Results and 3.7 Limitations draft 1 by Opei with Claude in report/sections/03-solution-evaluation.md; 3.1-3.5 owners to write; 2026-12-17: §3.6 draft 2 with Tables 3-4 and Figure 2; §3.7 merged with Perfect's version) 2026-12-18 (Opei): §3.1–3.7 trimmed for the 4–7 page limit (every number kept with its evidence file); tables renumbered 1–5 with the Twi table added to report/figures. | 
| R4 | Ethical analysis (10%) | Opei | V5 | drafted | done (2026-12-18, Opei): all slots filled including Twi (#45); trimmed to the page limit (#47); header set to final |
| R5 | Each member's contribution | all | none | one paragraph each | done (2026-12-18): four lines in report/sections/05-contributions.md (Elise's merged in #49; Perfect, Nana and Opei lines shortened by Opei, #47). |
| R6 | Integrator checks (every claim vs evidence), writing quality (10%) | Nana (Elise checks Nana's sections) | R1–R5 | report/integrator-checks.md all fixed | doing (2026-12-17: pass 1 on main 64bac16: §1, §2 Twi, §3.3, §3.7, §4 checked, numbers recomputed; 23 rows (2 of them "ok"), 6 block the final PDF, mostly §4 slots and Twi TBDs; report/integrator-checks.md) |
| R7 | Slides and presentation | Nana + all | R3 | deck in slides/ | todo |
| R8 | Code organisation check (5%): README current, tests pass, no secrets | Elise, second person signs off | all | note in this table | doing (2026-12-17: pass 1 on main, evidence/r8-repo-check.md; 2026-12-18: pass 2 on main 7a771e0: 323 passed, 9 skipped after adding openpyxl to requirements.txt; no secrets, data or big files; README map fixed. Re-run after #46, #47, #49 and #50 merge; second sign-off: nobody yet) |

## Cut order if time runs short (cut from the bottom first)

Already cut for the sprint (2026-12-15): I3, I2, N4, E4, E5, T4. If still short: per-accent split and English vs Twi
table (Should), then Twi fine-tuning (fallback above).

Never cut: E3, N2, V2, V3. They carry the three research questions. T3 is the one exception: it is dropped only
through the Twi fallback above, and then the report gives Twi zero-shot results from T2 instead.

## Deliverables checklist
| Item | Owner | Proof file | Status |
|---|---|---|---|
| Code on GitHub, organised (rubric 5%) | Elise | repo URL in README; R8 sign-off | todo |
| GitHub link on page 1 of the report | Nana | report PDF | todo |
| Report 4–7 pages, required sections clearly marked | Nana | report PDF | todo |
| Problem identification (10%) | Elise | report/sections/01-problem.md | drafted, merged (2026-12-18); see R1 |
| Literature review (15%) | all | report/sections/02-literature.md | drafted, merged (2026-12-18); see R2 |
| Solution and evaluation (50%) | all | report/sections/03-solution-evaluation.md + evidence/ | drafted, merged (2026-12-18); see R3 |
| Ethical analysis (10%) | Opei | report/sections/04-ethics.md | drafted, merged (2026-12-18); see R4 |
| Each member's contribution | all | report/sections/05-contributions.md | drafted, merged (2026-12-18); see R5 |
| Writing quality (10%) | Nana (integrator) | report/integrator-checks.md all fixed | todo |
| Report uploaded to Canvas | Nana | Canvas receipt screenshot in evidence/ | todo |
| Presentation / viva prep (if required; ask the lecturer) | each | learnings/<area>.md | todo |
| Final repo check (no secrets, README and PLAN current) | Elise, second person signs off | note in this table | doing (pass 2, evidence/r8-repo-check.md; second sign-off still missing) |

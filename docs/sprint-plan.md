# Sprint plan to 18 Dec: how and why

Drafted 2026-12-15 by Kobina (Opei, Evaluation) with Claude. **Proposed; the team confirms it under P0.2.**

This file says *what* we do each day, *why*, and *which rubric item it feeds*. It holds **no status**: status lives
only in [PLAN.md](../PLAN.md), runs only in [experiments/log.md](../experiments/log.md), and choices only in
[docs/decisions.md](decisions.md). Step and experiment IDs below (E1, N2, V4, X3, ...) match PLAN.md where PLAN.md
has them; X1 to X7 are new experiment IDs proposed here.

## Everyone can work on everyone's part

Time is short, so an **owner is the person who answers for a task, not the only person allowed to do it**. Anyone may
pick up any task, as long as they:

1. say so in the team chat first, so two people don't do the same thing,
2. write "(X helping Y)" in the PR title, as with cover notes in [team-workflow.md](team-workflow.md),
3. ask the owner (or the owner's backup) to review the PR, so the owner can still explain it in the viva.

## The goal and the story

We submit a 4 to 7 page report and a working, tested repo by the morning of Fri 18 Dec. Both answer one question with
numbers: **how do speech recognition errors become wrong or invented facts in a clinical note, and can we catch
them?**

What the lecturer should take away, one line per research question (letters are filled from our own runs only):

- **RQ1, accuracy:** fine-tuning Whisper-small on African clinical speech changes WER by X, and errors on drug and
  dose words by Y.
- **RQ2, fairness:** the gap between the best and worst accent is Z points, and Twi speech is W points worse than
  English.
- **RQ3, safety:** note quality falls in a measurable curve as WER rises, and our grounding check catches N% of
  invented sentences, compared with two baselines.
- **Modality choice:** we compared three ways to make a note from a consultation and picked ours on measured evidence.

**Fixed for the sprint** (see PLAN.md "Cut for the sprint" and the ADRs):

- Clinician review is out (no time).
- Word timestamps, language auto-detection, accent-balanced training and the translate-first route stay cut.
- Grounding links each note sentence to transcript turns, not audio times (ADR-8, proposed in PR #4).
- Test consultations are the team's fictional text scripts (ADR-9, proposed in PR #4).
- The pipeline has no retrieval step, so the ablations remove the parts it does have: fine-tuning, few-shot
  examples, turn citations and each grounding tier.

**One open decision that shapes everything (ADR-9's open point):** where consultation audio comes from. It is needed
for the modality comparison, real ASR errors and the bilingual claim. Proposal: the four of us record the 10 scripts
ourselves on phones (about an hour in total), each with a signed one-line self-consent note (this answers P0.4 for
the sprint: we record only ourselves, reading fictional text). Simulated errors (ADR-9 option 2) are used **as well**,
to draw the WER curve.

## Tue 15 Dec (night): unblock everything

The tag after each step is the rubric item it feeds.

1. **All: confirm the idea, the roles and the five additions in PLAN.md (P0.2).** The additions: modality comparison
   (X4), WER curve (X3), grounding baselines (X5), per-accent results (X2), ablations (X6). *Solution & Eval*
2. **All: accept ADR-1 to ADR-3, ADR-8 and ADR-9 in docs/decisions.md (P0.3).** ADR-9: record the 10 scripts
   ourselves and also use simulated errors. ADR-3 names one note-writing LLM (step 4 decides which). *Solution &
   Eval, Code*
3. **Merge the open PRs in this order:** #2 (test evidence), #3 (Twi licence), #4 (c01 + script format, ADR-8/9),
   then #5 (medical term list) and #6 (scripts c02 to c10 + planted-error notes). #5 and #6 both append to
   journey.md and ai-tools-usage.md: keep both rows when the second one conflicts. *Code*
4. **Nana: pick the note LLM and the audio LLM.** Read the free-tier limits on the official pages (F0 check 3).
   Choose one text LLM for notes, and one model that accepts audio for the direct route (X4 route C). Log both in
   ADR-3. *Solution & Eval*
5. **Perfect: 1-step LoRA smoke test of Whisper-small on a Colab T4**, log saved to evidence/ (F0 check 2). Then
   **E1**: a seeded multi-accent AfriSpeech clinical test set from the **dev or test split only** (never train),
   with 2 to 3 accents held out from training. Include the 129 Twi-accented and 38 Akan/Fante clinical clips as a
   Ghanaian-accent group. The train split has 3,988 clinical clips. *Solution & Eval*
6. **Kobina, then Elise: UGSpeechData Akan.zip (7.13 GB).** Check the MD5 (`a5eb315db0cbc5a92995956c08d61c71`), put
   it on Drive, share it with Elise. Success or failure is the Twi go/no-go (T1). *Solution & Eval*
7. **N3: scripts c01 to c10** with gold `key_facts`, Twi patient turns, and doses checked against the Ghana Standard
   Treatment Guidelines 2017 (`dose_check` field). c01 is in #4, c02 to c10 in #6. After #4 merges, c01 gets the same
   `twi_checked_by`, `facts_checked_by` and `dose_check` fields. *Solution & Eval*
8. **V1, Opei:**
   - a. Medical term list for medical-term recall (1,325 terms, rebuilt by `data_scripts/medical_terms/`), in #5.
   - b. Metric functions in `src/evaluation/`: CER, medical-term recall, note fact precision and recall against
     `key_facts`, invented-sentence rate, best-to-worst group gap, bootstrap confidence intervals and a paired
     bootstrap test, each with pytest on hand-worked examples. *Solution & Eval, Code*
9. **V4 test set, Opei:** 47 notes with one planted error each (wrong dose, wrong drug, unsupported sentence, wrong
   finding, negation flip), 404 labelled sentences, rebuilt by `data_scripts/make_planted_errors.py`, in #6.
10. **Each person: claim 2 papers in knowledge/reading-list.md (P0.6)** and write 3 lines each: the claim, the
    method, how we use it. *Lit review*

## Wed 16 Dec: build day

By tonight every part runs once on real inputs, and the first rows are in experiments/log.md. Every run gets a log
row and a file in evidence/, or it does not go in the report.

**Morning (by 10:00)**

- **Elise: Twi go/no-go (T1).** GO if Akan.zip downloaded and the MD5 matches. Otherwise the PLAN.md Twi fallback:
  zero-shot only, stated in the report. Record the decision in PLAN.md. *Solution & Eval*
- **All: record the 10 scripts (if ADR-9 is accepted as proposed).** Doctor turns in English, patient turns in Twi
  or mixed, on a phone in a quiet room, one file per consultation. A second take of 3 scripts with background noise
  (market or traffic) for the robustness test. Audio goes on the shared drive, **never GitHub**, and each reader
  signs a one-line self-consent note. *Solution & Eval, Ethics*

**Day**

- **Perfect: E2 then E3.** Zero-shot Whisper-small on the E1 test set (E2), then one LoRA fine-tune on the AfriSpeech
  clinical train split (E3), scored on the same test set. Adapter on Hugging Face with a model card saying "research
  prototype, not for clinical use". *Solution & Eval*
- **Elise: T2.** Zero-shot Twi candidates (MMS, Whisper) on 50 to 100 held-out Akan clips. WER and CER with the
  ADR-6 normalisation; write the rule for Twi letters (ɛ, ɔ) first. If GO, start T3: fine-tune the best candidate on
  a small Akan subset. *Solution & Eval*
- **Nana: N1, note generator.** Turns in, SOAP JSON out (architecture interface 3). Fixed template, 2 worked
  examples, every sentence cites turn IDs. Log every prompt and output. Inputs: the 10 scripts. *Solution & Eval*
- **Nana: N2, grounding check in three tiers.** (a) trust the model's own citations; (b) fuzzy-match the key facts
  (drug, dose, number, symptom) against the cited turns; (c) an off-the-shelf entailment (NLI) model checks each
  cited turn against the sentence. Flag a sentence when the chosen tier finds no support. Scored on the 47
  planted-error notes. *Solution & Eval*
- **Opei: error injector for the WER curve (X3).** Gold transcript and target WER in; substitutions, deletions and
  insertions out. Error patterns start from Prosit 3's real Whisper errors (`evidence/s1-whisper-small-d1.csv` in
  the Prosit 3 repo, 20 clinical clips) and switch to E2's errors when they land. Drug names weighted up, fixed seed,
  tested that measured WER is within ±2 points of the target. *Solution & Eval*

**Evening**

- **Nana (Opei backup): I1, one command end to end.** Audio and turn list in, then ASR, note, flags. Run it on 3
  recorded consultations. *Solution & Eval, Code*
- **All: literature notes done**, so the literature review can be written on Thursday. *Lit review*

## Thu 17 Dec: experiments, then writing

By noon all experiments have run. Every number goes into experiments/log.md and evidence/ before anyone writes it
into the report.

| # | Experiment (PLAN ID) | What is compared | Metric | Owner | Rubric |
| --- | --- | --- | --- | --- | --- |
| X1 | RQ1 accuracy (E2, E3, T2, T3) | Zero-shot vs LoRA Whisper (English); Twi candidates vs fine-tuned (or zero-shot only) | WER, CER, drug and dose recall, 95% bootstrap CIs | Perfect, Elise | Solution & Eval |
| X2 | RQ2 fairness (V2) | Per accent, seen vs held-out accents, English vs Twi turns | Per-group WER, best-to-worst gap with CI | Opei | Solution & Eval, Ethics |
| X3 | WER curve, RQ3 (V3) | Notes from gold transcripts with injected errors at 0, 5, 10, 20, 30, 40% WER, 3 seeds each | Fact recall, fact precision, invented-sentence rate, drug and dose errors | Opei | Solution & Eval |
| X4 | Modality comparison (V3) | (A) gold text to note, upper bound; (B) our ASR to LLM note; (C) an audio model writes the note directly; plus (B) on the noisy takes | Fact recall and precision, invented-sentence rate, seconds and cost per consultation | Nana, Opei | Solution & Eval |
| X5 | Grounding baselines (V4) | Tier a vs b vs c vs b+c, on the planted-error set | Flag precision, recall, F1; false-flag rate on true sentences | Opei, Nana | Solution & Eval |
| X6 | Ablations | Full system minus one part: no fine-tuning, no few-shot examples, no turn citations, each grounding tier off | Change in fact recall and in invented sentences caught | Opei | Solution & Eval |
| X7 | Real vs simulated errors (V3) | The 10 recorded consultations (real ASR errors) plotted on the X3 curve | Do the real points sit on the curve? | Opei | Solution & Eval |

Every "A beats B" claim gets a paired bootstrap test, so the report says *significant* only when it is. Negative
results are reported too.

**Writing (afternoon and evening)**

- **Opei: V2 and V3 tables, plus 3 figures in report/figures/:** WER-vs-fact-recall curve with real points
  overlaid; per-accent bar chart with error bars; modality comparison. *Solution & Eval*
- **Elise: R1, Problem identification (0.75 page):** clinic scene, African context with citations, why it is hard,
  our contributions. *Problem*
- **All, joined by Elise: R2, Literature review (1.25 pages):** five areas, each ending with what is missing and how
  we fill it. *Lit review*
- **Each owner: R3, their part of Solution and Evaluation (3 pages).** Opei writes the results and limitations.
  *Solution & Eval*
- **Opei: R4/V5, Ethical analysis (0.75 page)** with our own numbers (fairness gap, invented-sentence rate) and NLP
  ethics literature (to be read before citing: Bender et al. 2021; Blodgett et al. 2020; Hovy and Spruit 2016;
  Nekoto et al. 2020; Koenecke et al. 2020 and 2024). Covers automation bias, consent and data sovereignty, and the
  dataset licence question for a fine-tuned model. *Ethics*
- **All: R5, contributions.** One paragraph each, true to PLAN.md and journey.md. *Writing*
- **Elise + one other: R8, code check.** README "How to run" works from a clean clone, `pytest` passes, no secrets
  or audio, empty packages removed or filled. *Code*

## Fri 18 Dec (morning): assemble, check, submit

Confirm the exact cut-off time on Canvas on Thursday.

1. **Nana: build the report PDF from report/sections/.** GitHub link on page 1; 4 to 7 pages excluding references
   and figures; the five required sections named as in the brief: Problem identification, Literature Review,
   Solution and Evaluation, Ethical analysis, Each team member's contribution.
2. **Elise: R6, integrator check.** Every number in the report matches a row in experiments/log.md or a file in
   evidence/, and every citation has been opened by someone. Fixes tracked in report/integrator-checks.md.
3. **All: 15-minute read-through.** Each person reads a section they didn't write.
4. **Elise: merge everything to `main`, tag `v1.0-submission`, check the README.**
5. **Nana: upload to Canvas; receipt screenshot in evidence/.**

## Rubric coverage

| Rubric item | Weight | What answers it | Where the proof lives |
| --- | --- | --- | --- |
| Problem: clear, compelling, technical and societal | 10% | R1: clinic scene, invented-content risk | report section 1 |
| Problem: grounded in literature | | AfriSpeech-200, AfriSpeech-Dialog, Careless Whisper cited in R1 | references |
| Problem: African context | | Accented English plus Twi, Ghanaian clinics, per-accent results | X2, report section 1 |
| Problem: technically challenging | | Low-resource Twi, code-switching, error propagation, grounding | X3, X5 |
| Lit review: grasp, breadth, reputable, state of the art | 15% | 5 areas, 3 to 5 papers each, all read | reading-list.md "read by" column |
| Solution: developed, works | 50% | I1 end to end on recorded audio, tests pass | evidence/, pytest output |
| Solution: deep skill and knowledge | | LoRA fine-tuning, Twi ASR, error injector, 3-tier grounding with NLI | src/, report section 3 |
| Evaluation: done and reasonable | | X1 to X7, held-out accents, fixed seeds, bootstrap CIs, paired tests, negative results | experiments/log.md |
| Evaluation: how well it performs | | WER change, fact recall, flag F1, against baselines and an upper bound | report tables |
| Ethics: NLP ethics literature and critical thought | 10% | R4 with our own measured harms, automation bias, consent, licence question | report section 4 |
| Writing: quality, 4 to 7 pages, required sections | 10% | Page budget in report/outline.md, R6 integrator check | the PDF |
| Code organisation | 5% | Folder per stage, tests, README how-to-run, no secrets, R8 sign-off | repo, `v1.0-submission` tag |

## What sets the project apart, and what to cut first

1. **A curve, not a number** (X3): how fast note safety falls as recognition gets worse; real recordings on top (X7)
   show whether simulated errors behave like real ones.
2. **A design choice backed by data** (X4): cascade vs audio model on fact recall, invented sentences, speed, cost,
   including noisy audio.
3. **A fair test for the grounding check** (X5): three tiers and their combination, precision and recall on planted
   errors.
4. **Fairness on accents the model never saw** (X2), with confidence intervals.
5. **Ablations** (X6) showing each part earns its place.
6. **Honest science:** paired tests, negative results, plain limits (read speech, simulated errors, small test set,
   licence question).
7. **A small test set we built ourselves:** 10 fictional bilingual consultations with gold facts and planted errors.
8. **One command and a tagged repo** a grader can reproduce.

**If we fall behind, cut in this order:** (1) noisy takes in X4; (2) route C in X4, keep A vs B; (3) Twi
fine-tuning T3, report Twi zero-shot; (4) NLI tier c in X5, keep a vs b.

**Never cut:** E3, N1, N2, X2, X3, the 10 recordings (if ADR-9 is accepted as proposed) and the report sections.

# Ethics and data handling

The practical rules we follow while building. The report's ethical analysis (proposal section 4) argues the bigger
questions; this file is what we actually do.

## Data we use

| Data | Licence / terms | Where it lives | Notes |
|---|---|---|---|
| AfriSpeech-200 | see dataset card *(check licence, record it here)* | Hugging Face, downloaded by script | Prosit 3 recorded its licence in evidence/DATA-LICENCE.md; carry that over |
| UGSpeechData (Akan) | see dataset page *(check licence)* | downloaded by script | credit the University of Ghana HCI Lab |
| Our bilingual recordings | our consent form | restricted shared drive, **never GitHub** | fictional scripts only. **None: we recorded nobody** (T4 cut 2026-12-15; ADR-9 accepted 2026-12-16 with injected errors instead of recordings) |
| Our fictional consultation scripts (N3) | written by the team | `data_scripts/consultations/` in GitHub (text only) | invented names and stories; no real patient data. Twi text checked by a teammate before use |

## Recording volunteers (Phase 2, task T4)

Before any recording:
1. **Ask the lecturer (P0.4)** whether recording classmates or other volunteers needs Ashesi ethics committee
   approval. Save the answer below.
2. Use a written consent form that says what is recorded, why, who can access it, how long it is kept, that it will
   not be published, and that people can withdraw at any time.
3. Adults only. Volunteers read **fictional** scripts: no real symptoms, names or health information.
4. Each recording gets an ID; the list linking IDs to names is kept separately from the audio, by Elise only.
5. Delete the audio after grading, unless every volunteer agreed to longer storage.

**P0.4 outcome (2026-12-16):** we recorded nobody (ADR-9, option 2), so no consent form or ethics approval was
needed for this project. The steps above stay as the plan for any future recording.

## In the code and repo

- No audio, datasets, model weights, tokens, student IDs or personal data in GitHub (see .gitignore).
- Models we train go to Hugging Face with a model card that states: research prototype, not for clinical use, known
  accent and language gaps.
- The demo shows a clear "research prototype, not for clinical use" banner, and every note says it must be reviewed
  by a clinician.

## Risks we measure rather than assume

| Risk | How we measure it | Where reported |
|---|---|---|
| Worse accuracy for some accents or for Twi | V2 fairness table | report, ethics + results |
| Invented sentences in notes | V3 and V4 | report, ethics + results |
| Wrong drug or dose | medical-term recall (V1) | report, results |

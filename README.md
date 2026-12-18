# Ayamra Bilingual Notes: from doctor–patient speech to traceable English clinical notes (ICS4554 Final Project)

Doctors in Ghana speak with patients in accented English, Twi, or a mix of both, but the medical record is written in
English. We build and evaluate a pipeline that turns a recorded consultation into an accurate English clinical note,
checks that it works fairly across African accents, and links every sentence of the note back to the consultation
turns it came from (ADR-8), so anything the system invented can be flagged. We recorded no one: the test consultations
are fictional scripts with recognition errors injected at the rates we measured (ADR-9).

This project extends our Prosit 3 work (Ayamra dictation, Whisper on AfriSpeech-200):
https://github.com/ASU-MICS-2028/nlp-group-2-prosit-3

- **GitHub:** https://github.com/ASU-MICS-2028/nlp-group-2-final-project (also goes on page 1 of the report)
- **Team:** Perfect, Opei, Elise, Nana (ICS4554, Ashesi)
- **Start here:** [knowledge/understanding.md](knowledge/understanding.md) (the ask, the mental model, our hypotheses),
  then [docs/proposal.md](docs/proposal.md) (the case, by rubric section) and [docs/architecture.md](docs/architecture.md)
- **How we work together:** [docs/team-workflow.md](docs/team-workflow.md) (roles, branches, PRs, reviews, AI rules)
- **Current stage and who does what:** [PLAN.md](PLAN.md)

## The pipeline in one picture

```
consultation audio (doctor turns in English, patient turns in Twi / English)
   │
   ├── English turns ──► English ASR (Whisper, fine-tuned on AfriSpeech clinical) ──┐
   │                                                                                 ├─► transcript, one line per turn
   └── Twi turns ─────► Twi ASR (fine-tuned on Ghanaian speech) ────────────────────┘
                                                                                     │
                                                          note generator (LLM, SOAP template)
                                                                                     │
                                       grounding check: every note sentence ──► the turns it came from (ADR-8)
                                                                                     │
                                        English SOAP note, unsupported sentences flagged for the doctor
```

## Research questions

1. **Accuracy:** How much does fine-tuning improve English and Twi speech recognition on clinical speech, especially
   for medical terms?
2. **Fairness:** How large is the gap between the best and worst African accent, and between English and Twi speakers,
   including accents the model never saw in training?
3. **Safety:** How do speech recognition errors carry through into the clinical note, and how many invented
   (unsupported) note sentences can the grounding check catch?

## Repository map

| Folder | What lives there | Owner |
|---|---|---|
| `src/asr_english/` | English ASR: fine-tuning, inference, accent analysis | Perfect |
| `src/asr_twi/` | Twi ASR: baselines, fine-tuning, inference | Elise |
| `src/notes/` | Note generation and the grounding check (each sentence linked to transcript turns, ADR-8) | Nana |
| `src/pipeline/` | Meant to join ASR and notes into one run; only `__init__.py` so far (I1 not built) | Nana |
| `src/evaluation/` | WER/CER (carried over from Prosit 3), medical-term, fairness and note metrics | Opei |
| `app/` | Project web app: pages in `app/public`, FastAPI backend `app/main.py`, copies of our code in `app/lib` (ADR-11, ADR-13) | Nana |
| `tests/` | pytest suite for everything in `src/` and `app/` | everyone |
| `src/demo/` | Gradio demo (carried over from Prosit 3, extended) | Nana |
| `src/models/` | Whisper transcription of AfriSpeech clips to a CSV for the WER tool (carried over from Prosit 3) | Perfect |
| `src/manifest/` | Seeded test-set builder: picks clips and writes the manifest (carried over from Prosit 3, used for E1) | Perfect |
| `notebooks/` | Colab notebook for the Twi runs, T2 and T3 (`t2_t3_twi_asr.ipynb`) | Elise (run by Opei) |
| `.github/` | Pull request template | everyone |
| `data_scripts/` | Scripts that download or rebuild datasets. **No audio or datasets in the repo.** | Elise |
| `experiments/` | Run configs and `log.md` (one row per run) | everyone |
| `evidence/` | Raw output behind every number in the report | everyone |
| `docs/` | Proposal, architecture, decisions, ethics and data, team workflow, journey, AI-tools log | everyone |
| `knowledge/` | Brief, understanding, reading list, AI session notes | everyone |
| `learnings/` | One study note per area, for the viva | each owner |
| `report/`, `slides/` | Final report (4–7 pages) and presentation | Nana (integrator) |

## How to run

Nothing runs yet: we are in Phase 0 (planning). Commands are added here as each phase lands.

- Tests: `pip install -r requirements.txt` then `pytest`
- Secrets: copy `.env.example` to `.env` and add your Hugging Face token. Never commit `.env`.

## Ground rules (summary of CONTRIBUTING.md and AGENTS.md)

- Status lives only in `PLAN.md`; runs only in `experiments/log.md`; choices only in `docs/decisions.md`.
- Every number in the report has a file in `evidence/` or a row in `experiments/log.md`.
- No audio, datasets, model weights, tokens or personal data in this repo. Models go to Hugging Face and are linked.
- All consultation scripts are **fictional**. We never record or store real patient data.

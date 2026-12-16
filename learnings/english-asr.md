# Learnings: English ASR and accent fairness

Owner: Perfect   Backup: Opei

## What was done
- **E1:** a test set of 205 clips from AfriSpeech-200 `dev`: 9 accents, 15 clinical clips each, plus 10 general clips for
  the 7 accents that have them. Three accents (swahili, shona, siswati) are **held out**: never used in training.
- **E2:** zero-shot Whisper-small on those clips: WER 0.3141.
- **E3:** LoRA fine-tuning (decoder only, ADR-10) on 360 clinical clips from six other accents: WER 0.2783 on the same
  205 clips. Seen accents improved (0.3181 -> 0.2347). Held-out accents got worse in the headline number
  (0.3041 -> 0.3856) because one swahili clip fell into a repetition loop. Full table: `evidence/e3-compare.txt`.

## What this does and does not show
- One seed, one training run, 15 to 25 clips per accent, no confidence intervals yet. Small per-accent differences may
  be chance.
- Do not quote the "without loop clips" numbers alone. The loop is a real failure a user would see.
- This is English only, on read/dictated clips, not consultations. It says nothing yet about Twi or about notes.
- The trained model is in `data/e3-lora/` on one laptop (git-ignored), not on Hugging Face yet.

## How to check it
Setup: `pip install -r requirements.txt -r requirements-model.txt`, then from the repo root:

    PYTHONPATH=src python -m manifest.make_manifest --e1 --out data/e1
    PYTHONPATH=src python -m evaluation.run_eval data/e1/manifest.csv --model openai/whisper-small --out evidence/e2-whisper-small-zeroshot --by accent
    PYTHONPATH=src python -m manifest.make_manifest --e3-train --out data/e3-train
    PYTHONPATH=src python -m asr_english.finetune_lora data/e3-train/manifest.csv --out data/e3-lora --decoder-only
    PYTHONPATH=src python -m evaluation.run_eval data/e1/manifest.csv --model data/e3-lora --out evidence/e3-whisper-small-lora --by accent
    PYTHONPATH=src python data_scripts/compare_e2_e3.py

The E3 row groups come from `data_scripts/map_train_rowgroups.py` then `pick_e3_rowgroups.py` (already saved in
`evidence/e3-train-rowgroups.json`). Training on MPS may not give bit-identical numbers on a re-run.

## Glossary
- WER: (substitutions + deletions + insertions) / words in the reference. Above 1 is possible.
- Zero-shot: using the model as downloaded, with no training by us.
- LoRA: freeze the model's weights and train small add-on matrices instead.
- Encoder / decoder: the encoder turns audio into features; the decoder writes the text from them.
- Held-out accent: an accent used only for testing.
- Repetition loop: the model repeats the same word over and over, which adds many insertions.

## Viva practice
Viva practice: pending

## Sources used
- AfriSpeech-200 dataset (licence and citation: `evidence/DATA-LICENCE.md`).

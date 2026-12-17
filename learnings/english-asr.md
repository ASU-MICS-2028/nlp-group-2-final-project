# Learnings: English ASR and accent fairness

Owner: Perfect   Backup: Opei

## What was done
2026-12-16, E1 test set (Opei helping Perfect). 640 AfriSpeech-200 **test-split** clips (109 min), chosen with seed 42:
- ghana: every Twi, Akan and Akan (Fante) clip (76 clinical from 9 speakers, 40 general);
- the 6 accents with most train clinical clips (yoruba, igbo, hausa, swahili, idoma, ijaw): 30 clinical + 15 general;
- held-out: 36 accents with no train clips at all, up to 10 clinical clips each (257 clips, 62 speakers).
At most 5 clips per speaker in a seen/held-out cell. Dev is left free for E3's checkpoint choice; D1 (Prosit 3) lives
in dev, so E1 and D1 never share a clip. The indexes come from the dataset viewer API, so no audio is needed to
choose clips; `server_index.download_audio` fetches one clip's WAV by row number when E2/E3 need it (44.1 kHz as
served; `models.transcribe.decode_audio` resamples to 16 kHz). Mixed labels ("igbo and yoruba"), variant labels
("ijaw(nembe)"), "english" and "delta" are in no group. Train has 971 Twi clinical clips, so Twi is a seen accent
for E3. Not tested: the download on Colab, and whether 640 clips fit one T4 session for E2 + E3.

The 640-clip set above is E1. Both models were scored on it (results below). Our E3 training clips come from `train`, so none of
them are in this test set. Note that swahili, idoma and ijaw are "seen" in the dataset but were NOT in our E3 subset.

### Results on the 640-clip E1 set (2026-12-17; the headline results)
Same 640 clips, both models, WER with ADR-6 (evidence/e3-640-compare.txt, e3-640-loops.txt, log rows E2 and E3):

| Group | Clips | Zero-shot | LoRA | Change |
|---|---|---|---|---|
| All | 640 | 0.4340 | 0.4490 | +0.0149 (worse) |
| Accents E3 trained on | 251 | 0.3726 | 0.2838 | -0.0888 |
| In AfriSpeech train, not in our 360 clips (swahili, idoma, ijaw) | 132 | 0.3798 | 0.3935 | +0.0138 |
| Held out, no train clips at all | 257 | 0.5154 | 0.6263 | +0.1109 (worse) |

- Fine-tuning clearly helped the accents it trained on, and did not help overall. The held-out result is a negative
  result for the headline number and we report it as it is.
- Repetition loops drive it: 12 clips loop zero-shot, 8 after LoRA, but the LoRA loops are much longer (1,043 inserted
  words against 371). By accent, 26 of the 36 held-out accents got better and 10 got worse. Many held-out accents have
  5 clips from 1 speaker, so these per-accent changes are weak evidence.
- Without loop clips from either run (a sensitivity check, not the headline): all 0.3854 -> 0.3340, held-out
  0.4161 -> 0.4048.
- Not tested: a decoding limit that stops loops (we did not tune on the test set), more training data, encoder LoRA
  (ADR-10), more than one seed, confidence intervals (V2 tool is in `src/evaluation/fairness.py`, not yet run on these).
- Audio for the 640 clips: `data_scripts/prep_e1_from_parquet.py data/e1-640` (checks the fingerprint). Scoring:
  `run_eval` as in the pilot commands below with `data/e1-640/manifest.csv`, then
  `data_scripts/compare_e2_e3_640.py` and `data_scripts/loops_640.py`.

### Pilot run on 205 dev clips (2026-12-16, before the 640-clip set)
- **E1:** a test set of 205 clips from AfriSpeech-200 `dev`: 9 accents, 15 clinical clips each, plus 10 general clips for
  the 7 accents that have them. Three accents (swahili, shona, siswati) are **held out**: never used in training.
- **E2:** zero-shot Whisper-small on those clips: WER 0.3141.
- **E3:** LoRA fine-tuning (decoder only, ADR-10) on 360 clinical clips from six other accents: WER 0.2783 on the same
  205 clips. Seen accents improved (0.3181 -> 0.2347). Held-out accents got worse in the headline number
  (0.3041 -> 0.3856) because one swahili clip fell into a repetition loop. Full table: `evidence/e3-compare.txt`.

## What this does and does not show
- (Pilot) One seed, one training run, 15 to 25 clips per accent, no confidence intervals yet. Small per-accent differences may
  be chance.
- Do not quote the "without loop clips" numbers alone. The loop is a real failure a user would see.
- This is English only, on read/dictated clips, not consultations. It says nothing yet about Twi or about notes.
- The trained model is in `data/e3-lora/` on one laptop (git-ignored) and, since 2026-12-17, public on Hugging Face: https://huggingface.co/pea257/whisper-small-lora-afrispeech-clinical (merged weights plus a model card with the licence, the result and "not for clinical use").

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

### The 640-clip E1 set
```
pytest tests/test_make_test_set.py tests/test_server_index.py
cd src && python -m manifest.server_index test ../data/index/test.csv && python -m manifest.server_index train ../data/index/train.csv
python -m manifest.make_test_set ../data/index/test.csv ../data/index/train.csv --out ../data/e1/manifest.csv
```
Same fingerprint as evidence/e1-test-set-counts.md = same 640 clips.

## Glossary
- WER: (substitutions + deletions + insertions) / words in the reference. Above 1 is possible.
- Zero-shot: using the model as downloaded, with no training by us.
- LoRA: freeze the model's weights and train small add-on matrices instead.
- Encoder / decoder: the encoder turns audio into features; the decoder writes the text from them.
- Held-out accent: in E1, an accent with zero clips in the training split; in the pilot, one we chose not to train on.
- Repetition loop: the model repeats the same word over and over, which adds many insertions.
- Fingerprint: sha256 of the sorted clip ids; equal fingerprints mean the same test set.
- Speaker cap: at most 5 clips per speaker per cell, so one voice cannot decide a group's WER.

## Viva practice
Viva practice: pending

## Sources used
- AfriSpeech-200 dataset (licence and citation: `evidence/DATA-LICENCE.md`).

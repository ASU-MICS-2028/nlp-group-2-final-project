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

## How to check it
```
pytest tests/test_make_test_set.py tests/test_server_index.py
cd src && python -m manifest.server_index test ../data/index/test.csv && python -m manifest.server_index train ../data/index/train.csv
python -m manifest.make_test_set ../data/index/test.csv ../data/index/train.csv --out ../data/e1/manifest.csv
```
Same fingerprint as evidence/e1-test-set-counts.md = same 640 clips.

## Glossary (every technical term in one line)
- held-out accent: an accent with zero clips in the training split, so the model never heard it.
- fingerprint: sha256 of the sorted clip ids; equal fingerprints mean the same test set.
- speaker cap: at most 5 clips per speaker per cell, so one voice cannot decide a group's WER.

Viva practice: pending

## Viva practice (optional; AI may draft questions and answers; add "checked by: <name>" once a human confirms them)
1. Q:
   A:
2. Q:
   A:
3. Q:
   A:
4. Q:
   A:
5. Q:
   A:

## Sources used

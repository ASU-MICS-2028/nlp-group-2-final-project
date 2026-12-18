# Learnings: Twi data and Twi ASR

Owner: Elise   Backup: Perfect

## What was done
- **T1 data (2026-12-15 to 17).** We downloaded `Akan.zip` (7.13 GB) from UGSpeechData on Science Data Bank and
  checked its MD5 against the site (evidence/t1-akan-data-card.md). The licence is unclear (CC BY 4.0 on the DOI
  record, CC BY-NC-ND 4.0 on the project page), so we follow the stricter one: no audio in the repo, no sharing.
- **The zip is damaged.** Its table of contents points to the wrong places in the file, so `unzip` skipped 2,731 of
  18,787 clips and macOS tools stopped early. `src/asr_twi/extract_akan_zip.py` walks the file from the start, finds
  each file's own header, and keeps a file only if its checksum (CRC) matches the table. Result: 18,762 written,
  26 not found (evidence/t1-akan-extract-and-manifest.txt).
- **Train/test split by speaker.** `src/asr_twi/make_akan_manifest.py` reads the transcript spreadsheet, fixes
  lookalike symbols (Ↄ -> Ɔ, ℇ -> Ɛ), drops rows with no audio, and picks test speakers with seed 42 until there are
  500 test clips (max 10 per speaker). No speaker is in both sets, so the test score is about new voices.
  Train 15,742 clips / 612 speakers; test 500 clips / 82 speakers. Running it twice gives the same test set.
- **T2 and T3 (2026-12-17 to 18, run by Opei on Colab T4).** On the 500 test clips, Whisper-small cannot do Twi
  (WER 6.62), the MMS-1b-all Akan adapter gets WER 0.587 / CER 0.205 zero-shot, and fine-tuning only that adapter on
  4,000 train clips for 2 epochs gives WER 0.449 / CER 0.151 (evidence/t2-t3-twi-asr.txt,
  notebooks/t2_t3_twi_asr.ipynb). The first try skipped every clip because of a 12 s length limit (clips are ~23 s).

## How to check it
- Tests: `python -m pytest -q tests/test_extract_akan_zip.py tests/test_make_akan_manifest.py` (12 pass; full suite
  in evidence/t1-pytest.txt).
- Re-run: the two commands at the top of evidence/t1-akan-extract-and-manifest.txt (needs `Akan.zip`, outside git).

## Glossary (every technical term in one line)
- manifest: a CSV list of clips (id, audio path, reference transcript, speaker, gender) that a model reads.
- CRC: a short checksum of a file's bytes; if it matches, the bytes are almost surely the original ones.
- MD5: a checksum of the whole download, compared with the one the website publishes.
- speaker-disjoint split: test speakers never appear in training, so the model cannot just remember voices.
- seed: a fixed starting number for the random choice, so the same split comes out every time.
- adapter: a small set of extra layers added to a big frozen model; MMS has one per language, and T3 trains only it.
- CER: character error rate, like WER but counting letters; useful for Twi, where one wrong letter spoils a long word.
- speaker bootstrap: re-draw the 82 test speakers with replacement 2,000 times to get a 95% interval, because clips
  from one speaker are not independent.

## Sources used
- Wiafe et al., UGSpeechData, Science Data Bank, https://doi.org/10.57760/sciencedb.22298 (see evidence/DATA-LICENCE.md)
- Wiafe et al., Data in Brief 61 (2025) 111880 (paper; found by search, not read in full)
- Pratap et al. (2023), Scaling Speech Technology to 1,000+ Languages (MMS); model card facebook/mms-1b-all (check it exists)

Viva practice: pending

# T1: Akan data card (UGSpeechData, transcribed Akan subset)

Checked 2026-12-16 by Elise with AI, on Elise's laptop. Totals only: no audio, transcripts, speaker IDs or other
personal data are stored in this repo. Licence and source: evidence/DATA-LICENCE.md and
evidence/f0-feasibility-checks.md (Check 1).

## The file
- `Transcribed data/Akan.zip` from https://doi.org/10.57760/sciencedb.22298, downloaded in a browser, no login.
- Size 7,656,891,168 bytes (Finder shows 7.66 GB; the website's 7.13 GB is the same size in GiB).
- **MD5 a5eb315db0cbc5a92995956c08d61c71**, matches the website.
- Zip quirk: `unzip` warns "1955295331 extra bytes at beginning or within zipfile" and "bad zipfile offset", then
  "attempting to re-compensate" and extracts correctly. Python's `zipfile` fails ("Bad magic number for file header").
  So: **unzip with the `unzip` command, not Python.** Tested on 2 files only, not a full extraction.

## What is inside
- 18,787 `.mp3` clips in `Akan/selected transcribed audios/audios/` + one spreadsheet
  `selected transcribed audios.xlsx` (one sheet, 18,787 rows, one per clip). 18,787 matches Fig. 1 on the website.
- Spreadsheet columns: unamed, File No., IMAGE_PATH, IMAGE_SRC_URL, AUDIO_PATH, Transcriptions, SPEAKER_ID, ORG_NAME,
  PROJECT_NAME, LOCALE, GENDER, AGE, DEVICE, ENVIRONMENT, YEAR, Full Filename, Filename.
  The audio file name is in `Full Filename`; the text is in `Transcriptions`.
- Audio (1 clip checked with `file` and `afinfo`): MP3, 44.1 kHz, stereo, 64 kbps, about 23 s.
  **Must be converted to 16 kHz mono** before Whisper or MMS.
- Transcripts: 0 empty; median 33 words per clip.

## Totals from the spreadsheet
| What | Value |
|---|---|
| Clips | 18,787 (no duplicate file names) |
| Speakers (unique SPEAKER_ID) | 694; clips per speaker min 1, median 5, **max 558** |
| Gender (clips) | Male 10,920, Female 7,867 (same as website Fig. 1) |
| Age | 15 to 71, median 29 |
| Environment (clips) | Indoor 9,622, Outdoor 8,333, Other 501, Office 329, In a car 2 (same as Fig. 1) |
| Locale / year / project | all `ak_gh` / 2023 / `Waxal` |
| Images described | 1,984 unique image paths |

## What this means for us
- **Split train/test by speaker**, not by clip. One speaker has 558 clips; a random clip split would put the same voice
  in both and make the test score look better than it is.
- **Twi normalisation rule (open item in ADR-6):** transcripts use ɔ and ɛ, but some use lookalike symbols:
  `Ↄ` (380 times), `ℇ` (309), `ↄ` (2), and curly apostrophes `’` (1,496). Map Ↄ/ↄ→ɔ, ℇ→ɛ, ’→' before scoring,
  or WER counts correct words as wrong.
- **Akan variety:** not labelled (only `ak_gh`). The spelling uses ɔ/ɛ as in written Twi. Which dialect: **unverified**.
- **Waxal:** every row is tagged project `Waxal`. Community models named "waxal akan" on Hugging Face may have been
  trained on this same data, so they cannot be tested fairly on it (see Check 5).
- **Ethics:** some speakers are under 18 (minimum age 15). We use only audio and text, never speaker details, and
  report totals only.

## Not checked yet
- Full unzip of all 18,787 clips (only 2 extracted).
- Format and sample rate of clips other than the one checked.
- Whether every row in the spreadsheet has a matching mp3 and the other way round.

**Update 2026-12-17:** the advice above to use `unzip` was based on 2 files. On the full file `unzip` skipped 2,731
clips, so we use `src/asr_twi/extract_akan_zip.py` instead (18,762 written, 26 missing). Run log:
evidence/t1-akan-extract-and-manifest.txt.

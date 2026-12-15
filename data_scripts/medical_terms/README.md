# Medical term list (V1: medical-term recall)

The list lives in `src/evaluation/medical_terms.txt` (one term per line, 1,325 terms) and
`src/evaluation/medical_terms.csv` (same terms plus `category` and `source`). The medical-term recall metric reads
the `.txt` file: of the reference words that are on the list, how many did the ASR get right?

## Where the terms come from (`source` column)
- `c01`: key facts of consultation script c01 (PR #4).
- `afrispeech-clinical`: mined from all 5,051 clinical transcripts in the AfriSpeech-200 dev and test splits
  (1,820 dev + 3,231 test, `evie-8/afrispeech-200`, read 2026-12-15 through the Hugging Face datasets-server,
  text only). Kept if: in at least 2 transcripts, 5 or more letters, rare in general English (wordfreq Zipf < 3.3).
  Then typos, glued words (e.g. "inthe") and general/biology words were removed by hand (lists in merge_terms.py).
  `clinical` = disease, anatomy, procedure or finding; `drug` = drug or drug class.
- `common-ghana`: common drugs, conditions and symptoms in Ghanaian primary care, written by AI from memory;
  checked by Kobina (Opei), 2026-12-15.

Terms are single words, as our WER normaliser (ADR-6) leaves them: lower case, hyphens become spaces
("artemether-lumefantrine" is two terms). No numbers, because ADR-6 does not convert numbers.
The train split was NOT mined: test clips must never come from train (it is used for fine-tuning).

## Rebuild (about 15 minutes, needs internet)
```
pip install wordfreq
python data_scripts/medical_terms/download_clinical.py data/afrispeech_clinical.csv   # text only, git-ignored
python data_scripts/medical_terms/mine_candidates.py data/afrispeech_clinical.csv > data/candidates.txt
python data_scripts/medical_terms/build_starter.py data/terms
python data_scripts/medical_terms/merge_terms.py data/candidates.txt data/terms/medical_terms.csv data/terms
```
Then compare `data/terms/medical_terms.txt` with `src/evaluation/medical_terms.txt`.
Never commit the downloaded transcripts (CONTRIBUTING.md: no datasets in the repo).

## To add terms
Add each new consultation script's drugs and conditions (its `key_facts`) to `build_starter.py` and rebuild,
or append to both files by hand with `source` = the script ID.

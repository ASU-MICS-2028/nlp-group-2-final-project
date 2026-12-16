# Data licence and attribution

The reference transcripts in `evidence/d1-manifest.csv` and in the result CSVs come from AfriSpeech-200.

- Original: `intronhealth/afrispeech-200` on Hugging Face, tagged **CC BY-NC-SA 4.0** (checked 2026-12-05 through
  the public dataset API; access to the files is gated).
- Copy we used: `evie-8/afrispeech-200`, no licence tag (checked 2026-12-05).
- We treat these transcripts under the original licence: attribution, non-commercial use, share-alike. This is our
  reading, not legal advice.
- Attribution: Olatunji et al. (2023), AfriSpeech-200: Pan-African accented speech dataset for clinical and general
  domain ASR, TACL (arXiv:2310.00274).
- No audio and no model checkpoint is stored in this repository.

## UGSpeechData (Akan / Twi), checked 2026-12-15

- Dataset: Wiafe, I., Abdulai, J.-D., Ekpezu, A. O., et al., *UGSpeechData*, Science Data Bank,
  https://doi.org/10.57760/sciencedb.22298 (version V7). Paper: Wiafe et al., Data in Brief 61 (2025) 111880.
- Licence, two sources that disagree:
  - DOI metadata record (DataCite): **CC BY 4.0**.
  - Project page (hci-lab-ugspeechdata.github.io/speech_data_ghana_ug/): **CC BY-NC-ND 4.0**.
- We follow the stricter one (CC BY-NC-ND 4.0): cite the dataset, non-commercial use only, no audio in this repo,
  no redistribution of the data. Whether a model fine-tuned on it may be shared publicly is unclear under
  "NoDerivatives"; we flag this in the report. Our reading, not legal advice.
- Details and what is still unchecked: evidence/f0-feasibility-checks.md (Check 1 update).

The E2 and E3 result CSVs in `evidence/` also contain AfriSpeech-200 reference transcripts (205 clips) and our model
outputs, under the same attribution and terms as above.

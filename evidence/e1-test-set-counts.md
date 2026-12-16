# E1 test set: counts per group (AfriSpeech-200 test split, text index only)

Seed 42; at most 5 clips per speaker per seen/held-out cell; test index 6318 rows; train index 57818 rows.
Clip-id fingerprint (sha256 of sorted ids, first 16 hex): `736a43bc49a91110`

| group | accents | domain | clips | speakers | minutes | train clips of these accents (clinical / general) |
|---|---|---|---|---|---|---|
| ghana | akan, akan (fante), twi | clinical | 76 | 9 | 12.1 | 1037 / 639 |
| ghana | akan, akan (fante), twi | general | 40 | 7 | 6.2 | 1037 / 639 |
| seen:yoruba | yoruba | clinical | 30 | 24 | 3.8 | 8864 / 5505 |
| seen:yoruba | yoruba | general | 15 | 15 | 2.4 | 8864 / 5505 |
| seen:igbo | igbo | clinical | 30 | 22 | 4.5 | 5521 / 2562 |
| seen:igbo | igbo | general | 15 | 13 | 2.3 | 5521 / 2562 |
| seen:hausa | hausa | clinical | 30 | 19 | 4.8 | 4602 / 835 |
| seen:hausa | hausa | general | 15 | 9 | 2.1 | 4602 / 835 |
| seen:swahili | swahili | clinical | 30 | 16 | 5.2 | 4237 / 2051 |
| seen:swahili | swahili | general | 15 | 13 | 1.9 | 4237 / 2051 |
| seen:idoma | idoma | clinical | 30 | 13 | 4.4 | 1361 / 399 |
| seen:idoma | idoma | general | 12 | 6 | 2.3 | 1361 / 399 |
| seen:ijaw | ijaw | clinical | 30 | 10 | 2.8 | 1354 / 1003 |
| seen:ijaw | ijaw | general | 15 | 7 | 2.0 | 1354 / 1003 |
| held-out | 36 accents (listed below) | clinical | 257 | 62 | 52.6 | 0 / 0 |
| **total** | | | **640** | 237 | 109.4 | |

Held-out accents (no train clips after merging spellings): afo, agatu, anaang, bagi, bajju, bassa, berom, bini, brass, ebiobo, ekene, eket, ekpeye, eleme, etche, gbagyi, ibani, idah, igarra, ika, ikulu, itsekiri, jaba, jukun, kalabari, kanuri, khana, kubi, mada, mwaghavul, nyandang, obolo, ogbia, oklo, ukwuani, yala mbembe.
Command: `python -m manifest.make_test_set <test.csv> <train.csv> --out <manifest.csv> --counts <this file>`

Notes (2026-12-16):
- Indexes made with `python -m manifest.server_index` (dataset viewer API, text only, mirror evie-8/afrispeech-200).
  The train index has 57,818 of 57,819 rows: row 51701 returned HTTP 422 on every try. One missing train row can only
  matter if it were the only train clip of an accent marked held-out here.
- Speakers are few in some groups (Ghana clinical: 76 clips from 9 speakers; many held-out accents have 1 speaker), so
  accent and speaker are tangled. V2 confidence intervals should resample speakers, not clips.
- Train has 971 Twi clinical clips, so a Ghana row after E3 measures a SEEN accent, not a held-out one.

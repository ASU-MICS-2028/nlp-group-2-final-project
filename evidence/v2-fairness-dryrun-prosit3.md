<!-- Dry run of evaluation.fairness on Prosit 3 data (NOT a V2 result: one accent, 20 clips). -->
<!-- Command: python -m evaluation.fairness --run whisper-small=<prosit-3>/evidence/s1-whisper-small-d1.csv --run rnn-ctc=<prosit-3>/evidence/s1-rnn-d1.csv --terms <medical_terms.csv> -->
<!-- Inputs: Prosit 3 repo (ASU-MICS-2028/nlp-group-2-prosit-3) evidence files, main branch, read 2026-12-15. Term list identical to PR #5. -->
<!-- Purpose: show the tool reproduces Prosit 3's WERs exactly (0.3065 and 1.0217) and what the intervals look like on 20 clips. -->

# V2 fairness table

Inputs: whisper-small=s1-whisper-small-d1.csv, rnn-ctc=s1-rnn-d1.csv. Grouped by `accent`. Bootstrap: 2000 resamples, seed 42. WER/CER use ADR-6 normalisation (numbers not converted).

### whisper-small

group | clips | ref words | WER [95% CI] | CER [95% CI] | drug recall [95% CI]
---|---|---|---|---|---
setswana | 20 | 323 | 0.3065 [0.1964, 0.4609] | 0.1512 [0.0919, 0.2409] | 0.5833 [0.3000, 0.8750]
ALL | 20 | 323 | 0.3065 [0.1964, 0.4609] | 0.1512 [0.0919, 0.2409] | 0.5833 [0.3000, 0.8750]

Best-to-worst gap: not computed (fewer than 2 groups with 5+ clips).

### rnn-ctc

group | clips | ref words | WER [95% CI] | CER [95% CI] | drug recall [95% CI]
---|---|---|---|---|---
setswana | 20 | 323 | 1.0217 [0.9591, 1.0925] | 0.5286 [0.4961, 0.5677] | 0.0000 [0.0000, 0.0000]
ALL | 20 | 323 | 1.0217 [0.9591, 1.0925] | 0.5286 [0.4961, 0.5677] | 0.0000 [0.0000, 0.0000]

Best-to-worst gap: not computed (fewer than 2 groups with 5+ clips).

### Paired test: rnn-ctc vs whisper-small (same clips; negative difference = rnn-ctc has lower WER)

group | clips | WER whisper-small | WER rnn-ctc | difference [95% CI] | p | significant
---|---|---|---|---|---|---
ALL | 20 | 0.3065 | 1.0217 | +0.7152 [+0.5643, +0.8194] | 0.000 | yes
setswana | 20 | 0.3065 | 1.0217 | +0.7152 [+0.5643, +0.8194] | 0.000 | yes

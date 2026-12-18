# Table 3. WER by speaker group, zero-shot vs LoRA, with 95% intervals that re-draw speakers (640 test clips)

| Group (E1 test set, 640 clips) | Speakers | WER zero-shot [95% CI] | WER LoRA [95% CI] |
|---|---|---|---|
| Ghana (twi, akan, fante) | 13 | 0.338 [0.275, 0.400] | 0.231 [0.184, 0.282] |
| All accents with AfriSpeech train data (Ghana + 6) | 175 | 0.375 [0.342, 0.410] | 0.320 [0.269, 0.393] |
| Held out (36 accents, no train data) | 62 | 0.515 [0.413, 0.641] | 0.626 [0.400, 0.866] |
| Best-to-worst gap across the 8 groups | | 0.190 [0.123, 0.345] | 0.395 [0.247, 0.763] |

Source: evidence/v2-fairness.md. Used in §3.6 (RQ2); Figure 2 plots the same intervals.

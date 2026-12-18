# Table 2. Twi word and character error rates on 500 UGSpeechData Akan test clips (82 unseen speakers), 95% intervals re-draw speakers

| Model (500 Twi clips, 16,449 words) | WER [95% CI] | CER [95% CI] | S / D / I |
|---|---|---|---|
| Whisper-small, zero-shot | 6.6171 [6.1535, 7.1268] | 5.4410 [5.0009, 5.8963] | 14,952 / 1,013 / 92,879 |
| MMS-1b-all + Akan adapter, zero-shot | 0.5865 [0.5608, 0.6132] | 0.2047 [0.1905, 0.2202] | 7,676 / 1,540 / 431 |
| MMS + Akan adapter, fine-tuned (T3) | 0.4493 [0.4168, 0.4858] | 0.1513 [0.1358, 0.1693] | 5,927 / 711 / 753 |

Source: evidence/t2-t3-twi-asr.txt; experiments/log.md rows T2-mms, T2-whisper, T3. Lower is better. Used in §3.4.

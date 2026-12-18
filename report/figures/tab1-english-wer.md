# Table 1. Word error rate by accent group, Whisper-small zero-shot vs LoRA (640 AfriSpeech-200 test clips)

| Group (640 clips) | Clips | Words | WER zero-shot | WER LoRA | Change |
|---|---|---|---|---|---|
| All | 640 | 9,785 | 0.4340 | 0.4490 | +0.0149 |
| Ghana, Yoruba, Igbo, Hausa | 251 | 3,784 | 0.3726 | 0.2838 | -0.0888 |
| In AfriSpeech train, not in our 360 | 132 | 1,888 | 0.3798 | 0.3935 | +0.0138 |
| Held out (no train clips) | 257 | 4,113 | 0.5154 | 0.6263 | +0.1109 |

Source: evidence/e3-640-compare.txt, evidence/e2-640-zeroshot.summary.txt, evidence/e3-640-lora.summary.txt. Lower is better. Used in §3.3.

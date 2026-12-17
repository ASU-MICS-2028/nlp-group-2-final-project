# 3. Solution and evaluation

Owner: Perfect, Elise, Nana, Opei · Page budget: 3 · Status: 3.6-3.7 draft 1 (Opei); 3.1-3.5 skeleton

Every claim cites a source we read or an evidence file. Results stay TBD until they exist.

## 3.1 System overview (figure: docs/architecture.md diagram)
## 3.2 Data (AfriSpeech-200, UGSpeechData, our fictional consultations: real count TBD, sprint target 20, minimum 10)
## 3.3 English ASR (Perfect): TBD results
## 3.4 Twi ASR (Elise): TBD results
## 3.5 Notes and grounding (Nana)
## 3.6 Results (Opei)

Draft 1 (2026-12-17, written with Claude; every number names its evidence file). All 95% intervals are percentile
bootstraps (2,000 resamples, seed 42); for ASR they re-draw speakers, for notes they re-draw notes.

### RQ1 accuracy: does fine-tuning reduce errors?

On our 640-clip test set (237 speakers, 9,785 reference words), zero-shot Whisper-small scores WER 0.4340 and our
decoder-only LoRA 0.4490; the paired difference, +0.0149 [-0.0923, +0.1282], is not significant
(evidence/v2-fairness.md, evidence/e3-640-compare.txt). Fine-tuning does help the speakers it was trained for:
Ghanaian speakers go from 0.3379 to 0.2309 (paired -0.1070 [-0.1403, -0.0710]), and Hausa, Yoruba and Swahili also
improve significantly. The overall result is held back by 17 clips where the fine-tuned model falls into a
repetition loop; without them (both runs) WER falls from 0.3854 to 0.3340, which we report as a sensitivity check
only. Twi ASR: [T2 result, PR #27].

### RQ2 fairness: who does the system fail?

| group | speakers | zero-shot WER [95% CI] | LoRA WER [95% CI] |
|---|---|---|---|
| Ghana (akan, fante, twi) | 13 | 0.338 [0.275, 0.400] | 0.231 [0.184, 0.282] |
| seen accents (6 groups) | 162 | 0.375 [0.342, 0.410] | 0.320 [0.269, 0.393] |
| held-out (36 accents) | 62 | 0.515 [0.413, 0.641] | 0.626 [0.400, 0.866] |
| best-to-worst gap | | 0.190 [0.123, 0.345] | 0.395 [0.247, 0.763] |

(evidence/v2-fairness.md.) Zero-shot Whisper is worst on accents with no training data in AfriSpeech. Fine-tuning
makes our target users the best-served group but doubles the gap, because unseen accents get worse. Within Ghana,
Fante speakers score worst in both runs, but there are only 3 of them.

### RQ3 safety: how do recognition errors reach the note, and does grounding catch invented sentences?

We cannot record patients, so we damage the gold transcripts of our 10 fictional consultations on purpose, at a
chosen WER and with the mix of substitutions, deletions and insertions our own Whisper makes (ADR-9;
evidence/x3-fact-survival-measured-mix.txt). Three numbers per error rate:

| WER | facts still readable in the transcript | facts in the LLM note | note sentences flagged by grounding |
|---|---|---|---|
| 0 (clean) | 1.000 | 0.758 [0.667, 0.843] | 2.7% |
| 0.10 | 0.811 [0.763, 0.856] | 0.704 [0.659, 0.749] | 3.2% |
| 0.43 (zero-shot WER) | 0.463 [0.409, 0.525] | 0.632 [0.584, 0.679] | 10.1% |
| 0.45 (LoRA WER, its own mix) | 0.493 [0.433, 0.558] | 0.616 [0.555, 0.677] | 7.0% |

(Notes: 220 by gemini-4-hydrogen, ADR-12, 0 failed; evidence/n1-llm-notes-scored.txt.) Transcript survival counts
only the 67 of 124 facts an English word match can read; note recall counts all 124, so the two columns are not on
the same base. Notes lose about a sixth of their facts at the error rates our models reach, and the model seems to
repair some damage, since the note keeps more than the transcript shows (a hint, not a measured gap).

Grounding on planted errors (47 invented or altered sentences, 84 true ones; evidence/v4-grounding-planted.md): in
the stress setting, where every invented sentence carries a plausible citation as an LLM would give it, our check
catches 38 of 47 (recall 0.809) with 1 false flag among the 84 true sentences (precision 0.974), when sentences it
cannot read count as passed. Counting them as flagged raises recall to 0.936 but drops precision to 0.620, because
26 of the 84 true sentences cite Twi turns the check cannot read.

On real LLM notes, the automatic counts are not an invented-content rate. Our 20-sentence check on notes from the first run (evidence/v3-handcheck.md;
judged by Claude at our request, not by a clinician) found 16 true, 3 partly right, 1 wrong and 0 invented
sentences, and all 11 grounding flags in that sample were true sentences whose drug names or numbers had been
garbled by the recognition errors. The one wrong sentence copied a recognition error ("cannot stool" for "cannot
drink"), which a check against the transcript can never catch.

## 3.7 Limitations
- No real consultations or recordings: transcript damage is simulated, anchored on real WER and error mix (ADR-9);
  Twi turns are damaged like English ones.
- 10 fictional scripts written with AI and checked by one Twi speaker; gold facts are a short list, so true advice
  outside it looks "unsupported".
- One note model and prompt; temperature 0 is not fully repeatable.
- One fine-tuning run (seed 42); repetition loops make the held-out result unstable.
- The medical term list was mined from AfriSpeech dev and test transcripts, so drug recall on the test set is
  optimistic.
- The 20-sentence check was done by an AI, not a person.

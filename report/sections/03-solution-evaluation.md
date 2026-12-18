# 3. Solution and evaluation

Owner: Perfect, Elise, Nana, Opei · Page budget: 3 · Status: 3.6-3.7 draft 1 (Opei); 3.1-3.5 skeleton

Every claim cites a source we read or an evidence file. Results stay TBD until they exist.

## 3.1 System overview

*Draft 1 (2026-12-17), checked by: nobody yet.*

![Figure 1. The pipeline as built. Speech recognition is measured on real speech; the note generator and grounding check run on scripted consultations with recognition errors injected at the measured WER and error mix. Dashed: evaluation only.](../figures/fig1-pipeline.svg)

The pipeline has four stages: (1) **ASR** transcribes English turns with Whisper-small (zero-shot or LoRA, §3.3) and Twi with MMS+Akan (§3.4); (2) the **note generator** (N1) writes an English SOAP note where each sentence cites its source turns; (3) the **grounding check** (N2) marks sentences supported, flagged, or unverifiable (§3.5); and (4) the doctor signs off. Without recorded consultations (ADR-9), stages 2–3 run on fictional scripts, clean or injected at stage-1 WERs and error mixes.

## 3.2 Data

*Draft 1 (2026-12-17), checked by: nobody yet.*

- **Accented English:** AfriSpeech-200 (Olatunji et al., 2023): 640 test clips (seed 42; 251 Ghana [Twi, Akan, Fante], Yoruba, Igbo, and Hausa; 132 other AfriSpeech-train accents; 257 across 36 held-out accents) and 360 clinical train clips (evidence/e1-test-set-counts.md).
- **Twi:** UGSpeechData Akan (Wiafe et al., 2025), speaker-disjoint: 15,742 train clips (612 speakers) and 500 test clips (82 other speakers, ≤10/speaker; remaining ~2,518 clips held out).
- **Consultations:** 10 fictional English–Twi scripts (c01–c10): 115 turns (76 English, 30 Twi, 9 mixed), reference SOAP notes, and 124 gold facts checked against Ghana Standard Treatment Guidelines (7th ed., 2017).
## 3.3 English ASR (Perfect)

We compare zero-shot Whisper-small with decoder-attention LoRA (Hu et al., 2022; rank 32, 360 clinical clips—60 each from twi, yoruba, zulu, setswana, igbo, hausa—3 epochs, lr 1e-3, 51 min on Apple M4) on the 640 test clips using shared WER normalisation (ADR-6).

| Group (640 clips) | Clips | Words | WER zero-shot | WER LoRA | Change |
|---|---|---|---|---|---|
| All | 640 | 9,785 | 0.4340 | 0.4490 | +0.0149 |
| Ghana, Yoruba, Igbo, Hausa | 251 | 3,784 | 0.3726 | 0.2838 | -0.0888 |
| In AfriSpeech train, not in our 360 | 132 | 1,888 | 0.3798 | 0.3935 | +0.0138 |
| Held out (no train clips) | 257 | 4,113 | 0.5154 | 0.6263 | +0.1109 |

Table 1. English WER. Source: evidence/e3-640-compare.txt. Lower is better.

**Findings.** LoRA improved Ghana, Yoruba, Igbo, and Hausa clips but showed no significant overall change (+0.0149 [-0.0923, +0.1282], p = 0.818, speakers re-drawn; evidence/v2-fairness.md); held-out accents rose non-significantly (+0.111 [-0.124, +0.359], p = 0.407). **Runaway output** drives much of this shift: 12 zero-shot and 8 LoRA clips have hypotheses over 2× the reference's words (LoRA's 8 add 1,043 words; evidence/e3-640-loops.txt). By letter count, 7 of the 12 and 3 of the 8 are references with words run together, not loops, and three LoRA clips give 619 of the 1,043 added words (evidence/e3-640-loops-classified.txt). Excluding the flagged clips (sensitivity only), WER falls 0.3854 to 0.3340 overall and 0.4161 to 0.4048 held-out (vs 0.3141 to 0.2783 in our 205-clip pilot; evidence/e3-compare.txt). A token cap of 8 tokens per second of audio plus 24, set on the 205 dev clips and applied by re-decoding the same 640 clips, gives overall WER 0.4175 zero-shot and 0.3850 LoRA, and held-out 0.4761 and 0.5018; the trained-on accents do not change (evidence/e3-640-guard-compare.txt). Paired over speakers, LoRA minus zero-shot is -0.0325 [-0.0855, +0.0251] overall (p = 0.263) and +0.0258 [-0.0952, +0.1533] on held-out accents (p = 0.734), so neither change is significant (evidence/v2-fairness-640-guard.md). These are single runs, and 8 LoRA clips still exceed 2× the reference. Model: https://huggingface.co/pea257/whisper-small-lora-afrispeech-clinical.
## 3.4 Twi ASR (Elise)

*Draft 1 (2026-12-18), written by Opei from evidence/t2-t3-twi-asr.txt while covering T2/T3; checked by: nobody yet (Elise to check).*

On the 500-clip Akan test set (82 unseen speakers; fingerprint 2a39c450f9e31895), we compare zero-shot Whisper-small (set to English as a floor), zero-shot **MMS-1b-all** with its Akan (`aka`) adapter (Pratap et al., 2023), and **T3**, which fine-tunes only the Akan adapter and output layer (2.2M of 965M parameters) on 4,000 subsampled train clips (plus 150 dev clips from 20 train speakers): 2 epochs, batch 16, lr 1e-3, 102 min on a Colab T4. CIs resample the 82 speakers; CER captures single-letter errors in long Twi words.

| Model (500 Twi clips, 16,449 words) | WER [95% CI] | CER [95% CI] | S / D / I |
|---|---|---|---|
| Whisper-small, zero-shot | 6.6171 [6.1535, 7.1268] | 5.4410 [5.0009, 5.8963] | 14,952 / 1,013 / 92,879 |
| MMS-1b-all + Akan adapter, zero-shot | 0.5865 [0.5608, 0.6132] | 0.2047 [0.1905, 0.2202] | 7,676 / 1,540 / 431 |
| MMS + Akan adapter, fine-tuned (T3) | 0.4493 [0.4168, 0.4858] | 0.1513 [0.1358, 0.1693] | 5,927 / 711 / 753 |

Table 2. Twi WER and CER. Source: evidence/t2-t3-twi-asr.txt; experiments/log.md rows T2-mms, T2-whisper, T3.

**Findings.** Whisper-small fails on Twi (92,879 English-like insertions). Zero-shot MMS misses over half of words despite mostly accurate characters; fine-tuning significantly cuts WER by 0.137 [0.119, 0.155] and CER by 0.0535 [0.0471, 0.0602].
## 3.5 Notes and grounding (Nana)

*Draft 2 (2026-12-17), checked by: nobody yet.*

**Note generation.** Transcripts (Twi untranslated) go to `gemini-4-hydrogen` (temperature 0, JSON output; ADR-12) with one fixed prompt requiring digits, preserved negatives, and per-sentence turn citations—yielding 220 valid notes (10 clean; 210 across 7 WER levels × 3 seeds). Saved notes are the evidence since temperature 0 is not fully deterministic.

**Grounding check (N2).** N2 checks each sentence against its cited turns alone: Tier a verifies turn existence; Tier b checks numbers, drug names, polarity, and ≥10% content-word overlap. Unreadable Twi turns become *unverifiable* unless a question-answer pair uses “daabi” to negate asked items.

**Planted errors.** We planted one error (wrong dose/drug/finding, flipped negation, or unsupported claim) in each of 47 variants of our 10 reference notes; in the stress setting, invented sentences carry plausible citations.

| Stress setting, tiers a+b (all 10 scripts) | Precision | Recall |
|---|---|---|
| No gloss, unverifiable = pass | 0.973 | 0.766 (36/47) |
| No gloss, unverifiable = flag | 0.620 | 0.936 (44/47) |
| Twi glossed by Gemini first | 0.896 | 0.915 (43/47) |
| Twi hand gloss (oracle) | 0.896 | 0.915 (43/47) |
| Baseline: Gemini as judge | 0.922 | 1.000 (47/47) |

Table 3. Grounding check on planted errors. Sources: evidence/v4-grounding-planted.md, evidence/v4-llm-grounding.md.

Unglossed, 26/84 true sentences (31%) rest on Twi and get no verdict (flagging them drops precision to 0.620); Gemini glossing matches the oracle exactly. Gemini-as-judge catches all 47 errors with 4 false flags (glossed N2 flags 3; unglossed 1) at one LLM call per note, whereas N2 is free and explainable (rules refined on all 10 scripts). **Generated notes:** N2 flags 2.7% clean and 10.1% at WER 0.43. In a 20-sentence check from an earlier 180-note run, all 11 flags were true (6 garbled drugs/numbers, 4 negation misreads—3 on “so you do not forget”, 1 garbled question—and 1 low overlap; evidence/v3-handcheck.md); the one wrong sentence copied an ASR error and passed.
## 3.6 Results (Opei)

95% CIs are percentile bootstraps over speakers for ASR (evidence/v2-fairness.md) and over notes for notes.

**RQ1 (accuracy).** Fine-tuning clearly improves Twi (-0.137 [-0.155, -0.119], §3.4) but not English overall (+0.0149 [-0.0923, +0.1282], §3.3).

**RQ2 (fairness).**

| Group (E1 test set, 640 clips) | Speakers | WER zero-shot [95% CI] | WER LoRA [95% CI] |
|---|---|---|---|
| Ghana (twi, akan, fante) | 13 | 0.338 [0.275, 0.400] | 0.231 [0.184, 0.282] |
| All accents with AfriSpeech train data (Ghana + 6) | 175 | 0.375 [0.342, 0.410] | 0.320 [0.269, 0.393] |
| Held out (36 accents, no train data) | 62 | 0.515 [0.413, 0.641] | 0.626 [0.400, 0.866] |
| Best-to-worst gap across the 8 groups | | 0.190 [0.123, 0.345] | 0.395 [0.247, 0.763] |

Table 4. WER by speaker group. Source: evidence/v2-fairness.md; Figure 2 plots every group.

Fine-tuning makes Ghana best-served (-0.107 [-0.140, -0.071]; Hausa, Yoruba, and untrained Swahili also improve significantly, while Igbo does not, p = 0.080). Because held-out worsening (+0.111 [-0.124, +0.359]) is non-significant, the doubled gap is a warning, not a proven shift. Twi (WER 0.449) uses a separate test set and is reported apart.

![Figure 2. WER per accent group with 95% intervals (speakers re-drawn), zero-shot and LoRA.](../figures/fig2-fairness.png)

**RQ3 (safety).** Transcripts are damaged with Whisper's error mix (ADR-9), then turned into notes and checked.

| WER | facts still readable in the transcript | facts in the LLM note | note sentences flagged by grounding |
|---|---|---|---|
| 0 (clean) | 1.000 | 0.758 [0.667, 0.843] | 2.7% |
| 0.10 | 0.811 [0.763, 0.856] | 0.704 [0.659, 0.749] | 3.2% |
| 0.43 (zero-shot WER) | 0.463 [0.409, 0.525] | 0.632 [0.584, 0.679] | 10.1% |
| 0.45 (LoRA WER, its own mix) | 0.493 [0.433, 0.558] | 0.616 [0.555, 0.677] | 7.0% |

Table 5. Error propagation at 4 of 8 WER levels (220 notes, 0 failed; evidence/n1-llm-notes-scored.txt).

Transcript survival scores the 67/124 English-checkable facts; note recall scores all 124. Notes lose ~1/6 of facts at our measured WERs, and flags track transcript damage and rule friction rather than invention (§3.5).

## 3.7 Limitations
- **Simulated consultations:** ASR uses dataset clips, not clinic dialogue; the English-calibrated injector does not model real Twi errors.
- **Single runs & sparse speakers:** One seed per model and no tuning; the token cap came after the main runs and its gains are not significant; 38/45 English accents have ≤5 speakers (evidence/e1-640-speakers.csv).
- **Unmeasured invention rate:** The gold-fact evaluator flags ~35% of clean sentences (mostly valid advice); one team member (not a clinician) ran the 20-sentence audit.
- **Data & note caveats:** One LLM (ADR-12); terms mined from AfriSpeech dev/test; damaged Akan zip (26 missing on extraction, 27 dropped rows, 11 bad checksums), unverified dialect (`ak_gh`), 58% male clips, ages 15–71, restrictive licences (evidence/DATA-LICENCE.md). Fixing c03 turn 2 after generating the 220 notes left all 22 main-run c03 notes missing excessive thirst (understating Table 5 recall; Table 3 used the fix).

# 3. Solution and evaluation

Owner: Perfect, Elise, Nana, Opei · Page budget: 3 · Status: 3.6-3.7 draft 1 (Opei); 3.1-3.5 skeleton

Every claim cites a source we read or an evidence file. Results stay TBD until they exist.

## 3.1 System overview

*Draft 1 (2026-12-17), checked by: nobody yet.*

![Figure 1. The pipeline as built. Speech recognition is measured on real speech; the note generator and grounding check run on scripted consultations with recognition errors injected at the measured WER and error mix. Dashed: evaluation only.](../figures/fig1-pipeline.svg)

The pipeline has four stages. (1) **Speech recognition** turns each turn into text: Whisper-small, zero-shot or LoRA-fine-tuned, for English (§3.3), and MMS with an Akan adapter for Twi (§3.4). (2) The **note generator** (N1) writes an English SOAP note in which every sentence lists the turns it came from. (3) The **grounding check** (N2) marks each sentence supported, flagged or unverifiable (§3.5). (4) The doctor reviews the note. With no recorded consultations (ADR-9), stages 2–3 run on scripted consultations, clean or with errors injected at the WER and error mix measured in stage 1.

## 3.2 Data

*Draft 1 (2026-12-17), checked by: nobody yet.*

- **Accented English:** AfriSpeech-200 (Olatunji et al., 2023): a fixed 640-clip test set (seed 42; 251 clips from the Ghana, Yoruba, Igbo and Hausa groups (the Ghana group also holds Akan and Fante clips that fine-tuning did not use), 132 from other accents in AfriSpeech train, 257 from 36 "held-out" accents with no train data) and 360 train clips for fine-tuning (evidence/e1-test-set-counts.md).
- **Twi:** UGSpeechData Akan (Wiafe et al., 2025), split by speaker: 15,742 training clips (612 speakers) and 500 test clips (82 other speakers).
- **Consultations:** 10 fictional English–Twi scripts (c01–c10) on common outpatient cases: 115 turns (76 English, 30 Twi, 9 mixed), a reference SOAP note and 124 gold facts. A team member checked the Twi, facts and doses (Ghana Standard Treatment Guidelines).
## 3.3 English ASR (Perfect)

We compare Whisper-small as released with the same model fine-tuned with LoRA (Hu et al., 2022: small low-rank weight updates trained while the original weights stay frozen). Both are scored on the same 640 test clips with the same WER code and normalisation (ADR-6). **Fine-tuning:** 360 clinical train clips, 60 for each of six accents (twi, yoruba, zulu, setswana, igbo, hausa); LoRA rank 32 on the decoder attention only, 3 epochs, learning rate 1e-3, 51 minutes on an Apple M4 laptop.

| Group (640 clips) | Clips | Words | WER zero-shot | WER LoRA | Change |
|---|---|---|---|---|---|
| All | 640 | 9,785 | 0.4340 | 0.4490 | +0.0149 |
| Ghana, Yoruba, Igbo, Hausa | 251 | 3,784 | 0.3726 | 0.2838 | -0.0888 |
| In AfriSpeech train, not in our 360 | 132 | 1,888 | 0.3798 | 0.3935 | +0.0138 |
| Held out (no train clips) | 257 | 4,113 | 0.5154 | 0.6263 | +0.1109 |

Table 1. English WER. Source: evidence/e3-640-compare.txt. Lower is better.

**What this shows.** Fine-tuning helped the Ghana, Yoruba, Igbo and Hausa clips, but not the set overall (paired change +0.0149 [-0.0923, +0.1282], p = 0.818, speakers re-drawn; evidence/v2-fairness.md), and the held-out WER rose from 0.515 to 0.626, but not significantly once speakers are re-drawn (+0.111 [-0.124, +0.359], p = 0.407; evidence/v2-fairness.md). This is a negative result for generalising from a few accents. **Why: repetition loops.** Transcripts more than twice the reference length (zero-shot 12 clips, LoRA 8 with 1,043 inserted words; evidence/e3-640-loops.txt) drive the overall number: without them (a sensitivity check only) WER is 0.3854 zero-shot against 0.3340 LoRA, and 0.4161 against 0.4048 on held-out accents. The 205-clip pilot pointed the other way (0.3141 vs 0.2783; evidence/e3-compare.txt). Model: huggingface.co/pea257/whisper-small-lora-afrispeech-clinical.
## 3.4 Twi ASR (Elise)

*Draft 1 (2026-12-18), written by Opei from evidence/t2-t3-twi-asr.txt while covering T2/T3; checked by: nobody yet (Elise to check).*

Whisper has no Twi, so we compare two zero-shot models and one fine-tune on the same 500-clip Akan test set (82 speakers, none in training; fingerprint 2a39c450f9e31895). **MMS-1b-all** (Pratap et al., 2023) is a 1-billion-parameter speech model with a small adapter per language (we use Akan, `aka`); **Whisper-small**, told the audio is English, is the floor. For **T3** we fine-tune only the Akan adapter and output layer (2.2 million of 965 million parameters) on 4,000 clips from training speakers: 2 epochs, 16 clips per update, learning rate 1e-3, about 102 minutes on a free Colab T4. We also report the character error rate (CER), since one wrong letter makes a long Twi word wrong. Intervals resample the 82 speakers.

| Model (500 Twi clips, 16,449 words) | WER [95% CI] | CER [95% CI] | S / D / I |
|---|---|---|---|
| Whisper-small, zero-shot | 6.6171 [6.1535, 7.1268] | 5.4410 [5.0009, 5.8963] | 14,952 / 1,013 / 92,879 |
| MMS-1b-all + Akan adapter, zero-shot | 0.5865 [0.5608, 0.6132] | 0.2047 [0.1905, 0.2202] | 7,676 / 1,540 / 431 |
| MMS + Akan adapter, fine-tuned (T3) | 0.4493 [0.4168, 0.4858] | 0.1513 [0.1358, 0.1693] | 5,927 / 711 / 753 |

Table 2. Twi WER and CER. Source: evidence/t2-t3-twi-asr.txt; experiments/log.md rows T2-mms, T2-whisper, T3.

**What this shows.** Whisper-small cannot transcribe Twi: it writes long English-like text (92,879 insertions). MMS works out of the box but gets more than half the words wrong, though most letters are right. Fine-tuning lowers WER by 0.137 [0.119, 0.155] and CER by 0.054 [0.047, 0.060]; both intervals exclude zero.
## 3.5 Notes and grounding (Nana)

*Draft 2 (2026-12-17), checked by: nobody yet.*

**Note generation.** Each transcript is sent to Gemini (`gemini-4-hydrogen`, temperature 0, JSON output; ADR-12) with one fixed prompt (short sentences, only what was said, numbers as digits, negatives kept, supporting turns listed per sentence; Twi passed untranslated). We generated 220 valid notes (10 clean, 210 damaged: seven WER levels, three seeds); temperature 0 was not fully deterministic, so the saved notes are the evidence.

**Grounding check.** N2 checks each sentence against the transcript alone, never the gold facts. Tier a checks that the cited turns exist. Tier b requires every number and drug name to appear in those turns, rejects opposite polarity ("no chest pain"), and needs 10% content-word overlap. N2 cannot read Twi, so a sentence resting on Twi is *unverifiable*, except that an answer is read with its question and "daabi" negates the items asked about.

**Planted errors.** We planted one error (wrong dose, drug or finding, flipped negation, or unsupported claim) in each of 47 variants of our 10 reference notes; in the stress setting each invented sentence carries a plausible citation.

| Stress setting, tiers a+b (all 10 scripts) | Precision | Recall |
|---|---|---|
| No gloss, unverifiable = pass | 0.973 | 0.766 (36/47) |
| Twi glossed by Gemini first | 0.896 | 0.915 (43/47) |
| Twi hand gloss (oracle) | 0.896 | 0.915 (43/47) |
| Baseline: Gemini as judge | 0.922 | 1.000 (47/47) |

Table 3. Grounding check on planted errors. Sources: evidence/v4-grounding-planted.md, v4-llm-grounding.md.

Unglossed, 26 of 84 correct sentences (31%) rest on Twi and get no verdict; a Gemini gloss fixes this, matching the hand-gloss oracle exactly. Gemini as judge catches all 47, with 4 false flags, all diagnoses the doctor did not say in those words (N2 with the gloss flags 3 of them), but costs a call per note; N2 is free and explains each flag. The rules were refined on all ten scripts. **On generated notes** N2 flags 2.7% of sentences on clean transcripts and 10.1% at WER 0.43. In a 20-sentence sample from an earlier 180-note run, all 11 flagged sentences were correct: 6 had garbled drug names or numbers, 4 came from a negation rule misreading “so you do not forget”, and 1 had little word overlap (evidence/v3-handcheck.md). The one wrong sentence copied a recognition error and passed: N2 is only as reliable as the transcript.
## 3.6 Results (Opei)

All 95% intervals are percentile bootstraps, over speakers for ASR (clips from one speaker are not independent; evidence/v2-fairness.md) and over notes for notes.

**RQ1 (accuracy).** Fine-tuning clearly helps Twi (-0.137 [-0.155, -0.119], §3.4) but not English overall (+0.0149 [-0.0923, +0.1282] with speakers re-drawn, §3.3).

**RQ2 (fairness).**

| Group (E1 test set, 640 clips) | Speakers | WER zero-shot [95% CI] | WER LoRA [95% CI] |
|---|---|---|---|
| Ghana (twi, akan, fante) | 13 | 0.338 [0.275, 0.400] | 0.231 [0.184, 0.282] |
| All accents with AfriSpeech train data (Ghana + 6) | 175 | 0.375 [0.342, 0.410] | 0.320 [0.269, 0.393] |
| Held out (36 accents, no train data) | 62 | 0.515 [0.413, 0.641] | 0.626 [0.400, 0.866] |
| Best-to-worst gap across the 8 groups | | 0.190 [0.123, 0.345] | 0.395 [0.247, 0.763] |

Table 4. WER by speaker group. Source: evidence/v2-fairness.md; Figure 2 plots every group.

Fine-tuning makes our target users the best-served group (Ghana -0.107 [-0.140, -0.071]; Hausa, Yoruba and Swahili also improve significantly). Held-out accents get worse in point estimate (+0.111 [-0.124, +0.359]), so the doubled gap is a warning, not a measured effect. Twi (WER 0.449 after fine-tuning) is measured on a different test set, so we do not rank it among these groups.

![Figure 2. WER per accent group with 95% intervals (speakers re-drawn), zero-shot and LoRA.](../figures/fig2-fairness.png)

**RQ3 (safety).** We damage our 10 transcripts at a chosen WER with our Whisper's error mix (ADR-9), then generate and check notes.

| WER | facts still readable in the transcript | facts in the LLM note | note sentences flagged by grounding |
|---|---|---|---|
| 0 (clean) | 1.000 | 0.758 [0.667, 0.843] | 2.7% |
| 0.10 | 0.811 [0.763, 0.856] | 0.704 [0.659, 0.749] | 3.2% |
| 0.43 (zero-shot WER) | 0.463 [0.409, 0.525] | 0.632 [0.584, 0.679] | 10.1% |
| 0.45 (LoRA WER, its own mix) | 0.493 [0.433, 0.558] | 0.616 [0.555, 0.677] | 7.0% |

Table 5. Error propagation at four of the eight WER levels (220 notes by gemini-4-hydrogen in all, 0 failed; every level is in evidence/n1-llm-notes-scored.txt).

Transcript survival counts the 67 of 124 facts an English word match can read; note recall counts all 124. Notes lose about a sixth of their facts at our models' error rates. As the sampled flags were true sentences (§3.5), the flag rate reflects transcript damage and rule misreads, not invention.

## 3.7 Limitations
- **No consultation audio.** ASR is measured on dataset clips, not doctor–patient talk or code-switched speech; notes come from scripts damaged by an injector calibrated on English, which does not model real Twi errors.
- **Single runs, no tuning.** One run and seed per model, no hyperparameter search, no decoding guard against loops.
- **Few speakers.** 38 of 45 English accents have 5 or fewer speakers (evidence/e1-640-speakers.csv), so per-accent numbers are noisy and best-to-worst gaps lean high.
- **No invented-content rate.** Our evaluator marks about 35% of clean-note sentences "unsupported", mostly true advice missing from the gold facts; the 20-sentence check was reviewed and corrected by one team member, not a clinician.
- **Other.** One note model (ADR-12); a term list mined from AfriSpeech dev and test transcripts; a damaged Akan archive (26 clips missing, 11 failed checksums); licences that restrict sharing (evidence/DATA-LICENCE.md). One Twi line (c03, turn 2) was corrected after the 220 notes were generated. With the earlier wording the note model read it as "does not feel the diabetes much", so none of the 22 c03 notes in the main run records the patient's excessive thirst. The error-propagation numbers (Table 5) and the note-based rates use those notes, so c03 recall is understated; the grounding experiments in Table 3 were re-run on the corrected line. UGSpeechData Akan has no dialect label (we call it Twi), 58% of its clips are male voices and its speakers are aged 15 to 71.

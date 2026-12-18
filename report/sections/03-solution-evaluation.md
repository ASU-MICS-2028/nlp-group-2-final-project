# 3. Solution and evaluation

Owner: Perfect, Elise, Nana, Opei · Page budget: 3 · Status: 3.6-3.7 draft 1 (Opei); 3.1-3.5 skeleton

Every claim cites a source we read or an evidence file. Results stay TBD until they exist.

## 3.1 System overview

*Draft 1 (2026-12-17), checked by: nobody yet.*

![Figure 1. The pipeline as built. Speech recognition is measured on real speech; the note generator and grounding check run on scripted consultations with recognition errors injected at the measured WER and error mix. Dashed: evaluation only.](../figures/fig1-pipeline.svg)

The pipeline has four stages. (1) **Speech recognition** turns each turn of the consultation into text: Whisper-small, zero-shot or LoRA-fine-tuned, for English (§3.3) and a Twi model for Twi turns (§3.4). (2) The **note generator** (N1) turns the transcript into an English SOAP note in which every sentence lists the turns it came from. (3) The **grounding check** (N2) verifies each sentence against those turns and marks it supported, flagged or unverifiable (§3.5). (4) The doctor reviews the note, with the flags as a guide. Because we recorded no consultations (ADR-9), stages 2–3 run on our scripted consultations: either the clean script (a perfect transcript) or the script with recognition errors injected at the WER and error mix we measured in stage 1. Stage 1 is evaluated separately on real speech. The same code runs in a public web app (page 1).

## 3.2 Data

*Draft 1 (2026-12-17), checked by: nobody yet.*

- **Accented English:** AfriSpeech-200 (Olatunji et al., 2023). A fixed 640-clip test set from the test split (seed 42), and 360 clinical clips from the train split for fine-tuning, 60 for each of six accents (§3.3; evidence/e1-test-set-counts.md).
- **Twi:** the Akan subset of UGSpeechData (Wiafe et al., 2025), split by speaker: 15,742 training clips from 612 speakers and a 500-clip test set from 82 other speakers (evidence/t1-akan-extract-and-manifest.txt).
- **Consultations:** 10 fictional English–Twi scripts (c01–c10), each covering a common outpatient case such as malaria, hypertension or a urinary tract infection: 115 turns (76 English, 30 Twi, 9 mixed), a reference SOAP note, and 124 gold facts (symptoms, findings, diagnoses, drugs, doses, plans). A team member checked the Twi and the facts, and the doses against the Ghana Standard Treatment Guidelines. We planned 20 scripts and wrote 10, the agreed minimum. From the reference notes we built 47 notes with one planted error each (§3.5).
## 3.3 English ASR (Perfect)

We compare Whisper-small (openai/whisper-small) used as released with the same model fine-tuned with LoRA (low-rank adapters, a small set of extra weights trained while the original weights stay frozen). Both are scored on one fixed set of 640 AfriSpeech-200 test clips (seed 42, fingerprint 736a43bc49a91110) with the same WER code and text normalisation (ADR-6). Test clips are never used for training. Everything ran on one Apple M4 laptop (MPS), one run each, so we have no seed-to-seed spread.

**Fine-tuning set.** 360 clinical clips from the AfriSpeech train split, 60 for each of six accents (twi, yoruba, zulu, setswana, igbo, hausa). LoRA (rank 32) on the decoder attention projections q_proj and v_proj only, 3 epochs, batch 8, learning rate 1e-3, 135 steps, about 51 minutes (evidence/e3-lora-train.log). We trained the decoder only because adapting the encoder as well took about 165 s per step on this laptop, against about 2 s (ADR-10, proposed).

**Test set.** 251 clips from accents E3 trained on (116 Ghana/Twi clips and 45 each of hausa, igbo and yoruba), 132 clips from three accents that exist in AfriSpeech train but not in our 360 (swahili, idoma, ijaw), and 257 clips from 36 accents with no train clips at all ("held out"). The held-out group tells us whether fine-tuning on a few accents helps accents the model has not seen.

| Group (640 clips) | Clips | Words | WER zero-shot | WER LoRA | Change |
|---|---|---|---|---|---|
| All | 640 | 9,785 | 0.4340 | 0.4490 | +0.0149 |
| Accents E3 trained on | 251 | 3,784 | 0.3726 | 0.2838 | -0.0888 |
| In AfriSpeech train, not in our 360 | 132 | 1,888 | 0.3798 | 0.3935 | +0.0138 |
| Held out (no train clips) | 257 | 4,113 | 0.5154 | 0.6263 | +0.1109 |

Source: evidence/e3-640-compare.txt, evidence/e2-640-zeroshot.summary.txt, evidence/e3-640-lora.summary.txt. Lower is better.

**What this shows.** Fine-tuning clearly helped the accents it saw (0.3726 to 0.2838), but it did not improve the set overall (0.4340 to 0.4490, slightly worse) and the held-out WER rose from 0.515 to 0.626, but not significantly once speakers are re-drawn (+0.111 [-0.124, +0.359], p = 0.407; evidence/v2-fairness.md). A paired bootstrap on the 640 clips puts the overall change (+0.0149) at [-0.0883, +0.1270], p = 0.794, so it is not distinguishable from no change; the intervals resample clips, not speakers, so they are if anything too narrow (evidence/v2-fairness-640.md). Individually significant gains are in accents E3 trained on (twi, hausa, yoruba) and in swahili and the akan groups. This is a negative result for "fine-tune on a few accents and expect it to generalise", and we report it as such.

**Why: repetition loops.** We call a transcript a loop when it is more than twice the length of the reference. Zero-shot has 12 such clips (371 inserted words) and LoRA has 8 (1,043 inserted words); 3 clips loop in both (evidence/e3-640-loops.txt, which also lists the 36 held-out accents with their WERs). A few loops add far more words than the references contain, so they move WER a lot. As a sensitivity check only (not a result), removing every clip that loops in either run gives 0.3854 for zero-shot and 0.3340 for LoRA overall, and 0.4161 against 0.4048 on held-out accents. So the weak overall number is largely a few runaway transcripts, not uniformly worse recognition. By accent the picture is mixed: 26 of the 36 held-out accents improved and 10 got worse, with 5 to 10 clips each, so single-accent numbers are noisy.

**Limits.** One training run and one evaluation run, no seeds; a 360-clip training set; the 205-clip pilot (zero-shot 0.3141, LoRA 0.2783, evidence/e3-compare.txt) points the other way, which shows how much the result depends on which clips are scored. We did not tune the learning rate, rank or number of epochs, and we did not add loop protection (a repetition penalty or length cap) at decoding time, which is the first thing we would try. The merged model is public at https://huggingface.co/pea257/whisper-small-lora-afrispeech-clinical with a model card.
## 3.4 Twi ASR (Elise)

*Draft 1 (2026-12-18), written by Opei from evidence/t2-t3-twi-asr.txt while covering T2/T3; checked by: nobody yet (Elise to check).*

Whisper has no Twi, so we compare two zero-shot models and one fine-tune on the same 500-clip Akan test set from UGSpeechData (82 speakers, none of them in training; fingerprint 2a39c450f9e31895; §3.2). **MMS-1b-all** (Pratap et al., 2023) is a 1-billion-parameter speech model with a small language adapter per language; we load its Akan (`aka`) adapter. **Whisper-small** is scored as released, told the audio is English, as a floor. For **T3** we fine-tune only the MMS Akan adapter and output layer (2.2 million of 965 million parameters, 0.23%) on 4,000 clips from training speakers: 2 epochs, 16 clips per update, learning rate 1e-3, clips up to 30 s, about 102 minutes on a free Colab T4. A dev set of 150 clips from 20 other training speakers was used only to watch progress. WER uses the same code and normalisation as for English (ADR-6); we also report the character error rate (CER), because Twi words are long and a single wrong letter makes a whole word wrong. The 95% intervals resample the 82 speakers (2,000 resamples, seed 42), not clips, because clips from one speaker are not independent.

| Model (500 Twi clips, 16,449 words) | WER [95% CI] | CER [95% CI] | S / D / I |
|---|---|---|---|
| Whisper-small, zero-shot | 6.6171 [6.1535, 7.1268] | 5.4410 [5.0009, 5.8963] | 14,952 / 1,013 / 92,879 |
| MMS-1b-all + Akan adapter, zero-shot | 0.5865 [0.5608, 0.6132] | 0.2047 [0.1905, 0.2202] | 7,676 / 1,540 / 431 |
| MMS + Akan adapter, fine-tuned (T3) | 0.4493 [0.4168, 0.4858] | 0.1513 [0.1358, 0.1693] | 5,927 / 711 / 753 |

Source: evidence/t2-t3-twi-asr.txt; experiments/log.md rows T2-mms, T2-whisper, T3. Lower is better.

**What this shows.** Whisper-small cannot transcribe Twi: it writes long English-like text, so its WER is above 1 (92,879 inserted words for 16,449 reference words). The MMS Akan adapter works out of the box but gets more than half the words wrong (0.5865), while its CER of 0.2047 shows that most letters are right. Fine-tuning the adapter lowers WER by 0.137 [0.119, 0.155] to 0.4493 and CER by 0.054 [0.047, 0.060]; both intervals exclude zero. Most of the gain is fewer substituted words (7,676 to 5,927) and dropped words (1,540 to 711); inserted words rose slightly (431 to 753). Dev WER fell from 0.6209 to 0.4869 after epoch 1 and 0.4704 after epoch 2. Both zero-shot models gave the same WER to four decimals on two separate runs.

**Limits.** One training run and one seed, and no tuning of the learning rate, epochs or clip count. Test clips are read prompts from one dataset, not consultation speech, and we did not measure English medical words inside Twi sentences (T4/T5 were cut). 0.32% of letters in the transcripts are not in the adapter's alphabet, so MMS can never produce them. The archive is damaged: 26 clips were not found and 11 failed their checksum (evidence/t1-akan-extract-and-manifest.txt). A first T3 attempt with a 12 s clip limit kept no clips, because the clips are about 23 s long; only the limit and the batch size changed for the run reported here. The fine-tuned adapter is not public, because it is unclear whether the dataset's licence allows sharing a model trained on it (evidence/DATA-LICENCE.md).
## 3.5 Notes and grounding (Nana)

*Draft 2 (2026-12-17), checked by: nobody yet.*

**Note generation.** Each transcript is sent to Gemini (`gemini-4-hydrogen`, temperature 0, JSON output; ADR-12) with one fixed prompt. It asks for an English SOAP note in short sentences, limited to what was said, with numbers as digits, negatives kept, and the supporting turn numbers listed for every sentence. Twi turns are passed untranslated. We generated 220 notes, 10 from clean scripts and 210 from transcripts degraded by the X3 injector at seven WER levels (0.05–0.45, three seeds each); all were valid. Temperature 0 was not fully deterministic, so the saved notes, stored with model ID, date and prompt hash, are the evidence (evidence/n1-llm-notes-scored.txt).

**Grounding check.** N2 checks each sentence against the transcript alone; it never sees the gold facts, so it is independent of the evaluator in §3.6. Tier a checks that the cited turns exist. Tier b requires every number and drug name in the sentence to appear in those turns, rejects opposite polarity ("chest pain" vs "no chest pain"), and requires at least 10% content-word overlap (tuned on c01–c05). N2 cannot read Twi, so a sentence that passes but rests on Twi evidence is marked *unverifiable*. Two simple rules recover part of the Twi: an answer is read with the question it answers, and "daabi" ("no") negates the items asked about.

**Detecting planted errors.** We planted one error (wrong dose, drug or finding, a flipped negation, or an unsupported claim) in each of 47 reference notes (404 sentences). In the stress setting each invented sentence carries a plausible citation, as an LLM's would.

| Stress setting, tiers a+b (all 10 scripts) | Precision | Recall |
|---|---|---|
| Unverifiable counted as pass | 0.973 | 0.766 (36/47) |
| Unverifiable counted as flag | 0.620 | 0.936 |
| Twi read through the English gloss (oracle) | 0.896 | 0.915 |

Source: evidence/v4-grounding-planted.md.

Three details qualify these figures. Tier a's recall (10/47) is an artefact: it catches only planted sentences without a citation, which N1 never produces. A further 26 of 84 correct sentences (31%) rest on Twi turns and receive no verdict. And all three missed negation flips cite Twi or mixed turns, while the gloss oracle catches 8 of 8, so the check is weakest for Twi-speaking patients (see §4). Because the rules were refined on all ten scripts, c06–c10 is not a clean held-out set.

**Behaviour on generated notes.** N2 flags 2.7% of sentences on clean transcripts and 10.1% at E2's measured WER of 0.43. Of 20 sentences sampled from cases in which a check fired, all 11 flagged by N2 were in fact correct (evidence/v3-handcheck.md). Six were triggered by a drug name or number garbled in the transcript, four by the negation rule (for example "so you do not forget", or a garbled question that made the Twi "daabi" appear to deny the patient's period), and one by low word overlap. The one wrong sentence reproduced a recognition error ("cannot drink" heard as "cannot stool") and passed, because N2 can only be as reliable as the transcript it checks against. We therefore report precision and recall from the planted set only and leave the invented-content rate of generated notes as not measured.
## 3.6 Results (Opei)

Draft 2 (2026-12-17, written with Claude; every number names its evidence file). All 95% intervals are percentile
bootstraps (2,000 resamples, seed 42). For ASR they re-draw speakers, not clips, because clips from one speaker are not
independent (evidence/v2-fairness.md); for notes they re-draw notes.

### RQ1 accuracy: does fine-tuning reduce errors?

Section 3.3 gives the English results (Table 1). Re-drawing speakers instead of clips widens the overall paired
difference slightly, +0.0149 [-0.0923, +0.1282], still not distinguishable from zero. For Twi (§3.4, evidence/t2-t3-twi-asr.txt), Whisper-small cannot transcribe at all (WER 6.62), and fine-tuning the MMS Akan adapter lowers WER on 500 clips from 82 unseen speakers from 0.587 to 0.449, a change of -0.137 [-0.155, -0.119] with speakers re-drawn, so here fine-tuning clearly helps.

### RQ2 fairness: who does the system fail?

| Group (E1 test set, 640 clips) | Speakers | WER zero-shot [95% CI] | WER LoRA [95% CI] |
|---|---|---|---|
| Ghana (twi, akan, fante) | 13 | 0.338 [0.275, 0.400] | 0.231 [0.184, 0.282] |
| All accents with AfriSpeech train data (Ghana + 6) | 175 | 0.375 [0.342, 0.410] | 0.320 [0.269, 0.393] |
| Held out (36 accents, no train data) | 62 | 0.515 [0.413, 0.641] | 0.626 [0.400, 0.866] |
| Best-to-worst gap across the 8 groups | | 0.190 [0.123, 0.345] | 0.395 [0.247, 0.763] |

Source: evidence/v2-fairness.md (Table 3; Figure 2 plots the same intervals). Zero-shot Whisper serves accents with no
AfriSpeech training data worst. Fine-tuning makes our target users the best-served group: the paired change for
Ghanaian speakers is -0.107 [-0.140, -0.071], and Hausa, Yoruba and Swahili also improve significantly. For held-out
accents the point estimate gets worse (+0.111), but with only 62 speakers the interval [-0.124, +0.359] includes no
change, so the doubling of the gap is a warning, not a measured effect. Within Ghana, Fante speakers score worst in
both runs, but there are only 3 of them.

![Figure 2](../figures/fig2-fairness.png)

### RQ3 safety: how do recognition errors reach the note, and does grounding catch invented sentences?

We cannot record patients, so we damage the gold transcripts of our 10 fictional consultations on purpose, at a
chosen WER and with the mix of substitutions, deletions and insertions our own Whisper makes (ADR-9;
evidence/x3-fact-survival-measured-mix.txt). Three numbers per error rate (Table 4):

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

Grounding quality on planted errors and on these notes is reported in 3.5: in the stress setting the check catches
36 of 47 invented sentences with 1 false flag among 84 true ones (evidence/v4-grounding-planted.md), but on real notes
every flag in our 20-sentence sample was a true sentence with a garbled drug name or number (evidence/v3-handcheck.md;
AI-checked, reviewed by Nana). The flag rate in the table therefore tracks transcript damage, not invented content.

## 3.7 Limitations
- **Speech data is not consultation audio.** English accuracy is measured on AfriSpeech-200 clips (read clinical and general text), not on real doctor-patient talk. Our fictional consultation scripts exist only as text, so the notes are generated from perfect transcripts or transcripts damaged by an error injector (ADR-9), not from audio we recorded. The injector is calibrated to our measured English WERs (0.43 and 0.45); it damages Twi turns in the same way as English ones and does not model real Twi speech errors (evidence/n1-llm-notes-scored.txt).
- **One run, one machine.** Every WER is a single run on one Apple M4 laptop with no seeds, and we tuned nothing in the LoRA fine-tune. The 205-clip pilot and the 640-clip set gave different overall pictures for the same model (3.3), so the English results depend on which clips are scored.
- **Few speakers per accent.** Clips from the same speaker are not independent, so the per-accent intervals in evidence/v2-fairness-640.md, which resample clips, are too narrow. The group table in 3.6 resamples speakers instead (evidence/v2-fairness.md), which widens the intervals, but 38 of our 45 accents have 5 or fewer speakers (Twi 6, Fante 3; evidence/e1-640-speakers.csv). Best-to-worst gaps lean high because best and worst are picked from the same data.
- **Repetition loops are not controlled.** A few runaway transcripts move overall WER a lot (3.3). We did not add a decoding-time guard, and the loop-free numbers are a sensitivity check, not a result.
- **The note evaluator is not a human.** It marks about 35% of sentences "unsupported" even in notes from clean transcripts, because true advice that is not on the gold-fact list counts as unsupported, so we report no invented-content rate. The 20-sentence check of the evaluator covers a sample drawn where a check fired, not a random sample (evidence/v3-handcheck.md); it was judged by an AI (Claude) and reviewed by one team member, not by a clinician.
- **Model choice for the notes is a proposal.** The note generator uses the Gemini model chosen in ADR-12 (gemini-4-hydrogen), which is still "proposed"; notes from a different model or prompt could score differently.
- **The medical term list was mined from AfriSpeech dev and test transcripts,** so drug recall on the test set is optimistic.
- **Licences limit what we can share.** AfriSpeech-200 (CC BY-NC-SA 4.0) and UGSpeechData (CC BY-NC-ND 4.0) restrict redistribution and commercial use, so we publish summary tables, not per-clip Twi transcripts, and the model is research-only (evidence/DATA-LICENCE.md).
- **Twi is measured on read speech only.** Twi WER and CER come from 500 read clips of UGSpeechData (82 speakers), one training run and one seed (3.4). We have no Twi consultation audio and did not measure code-switched speech, so the Twi numbers say how well the model hears read Twi, not a clinic (evidence/t2-t3-twi-asr.txt).

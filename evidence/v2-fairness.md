# V2 fairness table on the 640-clip E1 test set (E2 zero-shot vs E3 decoder LoRA)

Command (from src/):
  python -m evaluation.fairness --run zero-shot=../evidence/e2-640-zeroshot.csv --run lora=../evidence/e3-640-lora.csv \
      --by group --heldout held-out --speakers ../evidence/e1-640-speakers.csv --terms evaluation/medical_terms.csv
  (Ghana sub-accents: same with --by accent and no --heldout/--terms.)
Date 2026-12-17; Linux, Python 3.13; transcripts from PR #32 (Perfect); no model was run for this table.
evidence/e1-640-speakers.csv = clip id, AfriSpeech speaker id, E1 group, accent for the 640 clips (from the E1 manifest,
  same clip-id fingerprint 736a43bc49a91110; no text or audio). 237 speakers.
Intervals re-draw SPEAKERS, not clips: one speaker's clips share a voice and a microphone, so treating them as
  independent makes intervals too narrow (review point on #12). Overall the two give almost the same interval
  (zero-shot ALL: speakers [0.3861, 0.4950], clips [0.3867, 0.4943]) because 237 speakers is many; small groups
  (Ghana: 13 speakers) are where it matters.
Groups: 'ghana' = akan, akan (fante), twi; 'seen:X' = accent with AfriSpeech train clips; 'held-out' = 36 accents
  with no train clips at all. E3 was trained on ghana, hausa, igbo and yoruba clips only (251 test clips;
  evidence/e3-640-compare.txt), so idoma, ijaw and swahili are seen by AfriSpeech but not by our LoRA.

### zero-shot

group | clips | speakers | ref words | WER [95% CI] | CER [95% CI] | drug recall [95% CI]
---|---|---|---|---|---|---
ghana | 116 | 13 | 1823 | 0.3379 [0.2749, 0.4003] | 0.1966 [0.1584, 0.2328] | 0.3636 [0.0000, 0.7273]
held-out (held out) | 257 | 62 | 4113 | 0.5154 [0.4126, 0.6408] | 0.2947 [0.2164, 0.3997] | 0.4810 [0.3509, 0.6143]
seen:hausa | 45 | 28 | 655 | 0.4305 [0.3354, 0.5312] | 0.2590 [0.1839, 0.3519] | 0.4118 [0.2000, 0.6000]
seen:idoma | 42 | 16 | 636 | 0.4167 [0.3055, 0.5357] | 0.2086 [0.1527, 0.2746] | 0.1667 [0.0000, 0.4286]
seen:igbo | 45 | 35 | 665 | 0.3955 [0.3055, 0.5071] | 0.2066 [0.1613, 0.2593] | 0.0000 [0.0000, 0.0000]
seen:ijaw | 45 | 16 | 517 | 0.4120 [0.3222, 0.5071] | 0.2114 [0.1602, 0.2636] | 0.0000 [0.0000, 0.0000]
seen:swahili | 45 | 28 | 735 | 0.3252 [0.2626, 0.3967] | 0.1772 [0.1307, 0.2358] | 0.8000 [0.0000, 1.0000]
seen:yoruba | 45 | 39 | 641 | 0.3885 [0.3026, 0.4854] | 0.2212 [0.1675, 0.2827] | 0.2500 [0.0000, 1.0000]
ALL | 640 | 237 | 9785 | 0.4340 [0.3861, 0.4950] | 0.2443 [0.2084, 0.2915] | 0.4275 [0.3252, 0.5329]

Best-to-worst WER gap (groups with 5+ clips): held-out 0.5154 - seen:swahili 0.3252 = 0.1903 [0.1228, 0.3445]. The same two groups came out best and worst in 34% of resamples. The gap leans high (best and worst are picked on the same data), so read it with the interval.

Seen accents WER 0.3750 [0.3421, 0.4098]; held-out accents WER 0.5154 [0.4126, 0.6408]

### lora

group | clips | speakers | ref words | WER [95% CI] | CER [95% CI] | drug recall [95% CI]
---|---|---|---|---|---|---
ghana | 116 | 13 | 1823 | 0.2309 [0.1840, 0.2823] | 0.0942 [0.0702, 0.1243] | 0.2727 [0.0000, 0.6435]
held-out (held out) | 257 | 62 | 4113 | 0.6263 [0.4000, 0.8659] | 0.3152 [0.1910, 0.4610] | 0.4051 [0.2537, 0.5570]
seen:hausa | 45 | 28 | 655 | 0.3588 [0.2582, 0.4644] | 0.1949 [0.1200, 0.2909] | 0.4118 [0.2000, 0.6667]
seen:idoma | 42 | 16 | 636 | 0.5645 [0.2534, 1.0001] | 0.3272 [0.1148, 0.6453] | 0.4167 [0.0000, 0.6667]
seen:igbo | 45 | 35 | 665 | 0.3368 [0.2543, 0.4366] | 0.1700 [0.1211, 0.2348] | 0.0000 [0.0000, 0.0000]
seen:ijaw | 45 | 16 | 517 | 0.4004 [0.3133, 0.4914] | 0.1947 [0.1492, 0.2407] | 0.0000 [0.0000, 0.0000]
seen:swahili | 45 | 28 | 735 | 0.2408 [0.1852, 0.2977] | 0.0890 [0.0633, 0.1237] | 0.8000 [0.0000, 1.0000]
seen:yoruba | 45 | 39 | 641 | 0.3027 [0.2304, 0.3785] | 0.1542 [0.1096, 0.2043] | 0.2500 [0.0000, 1.0000]
ALL | 640 | 237 | 9785 | 0.4490 [0.3473, 0.5644] | 0.2222 [0.1639, 0.2941] | 0.3969 [0.2841, 0.5122]

Best-to-worst WER gap (groups with 5+ clips): held-out 0.6263 - ghana 0.2309 = 0.3954 [0.2470, 0.7629]. The same two groups came out best and worst in 35% of resamples. The gap leans high (best and worst are picked on the same data), so read it with the interval.

Seen accents WER 0.3203 [0.2694, 0.3928]; held-out accents WER 0.6263 [0.4000, 0.8659]

### Paired test: lora vs zero-shot (same clips; negative difference = lora has lower WER)

group | clips | WER zero-shot | WER lora | difference [95% CI] | p | significant
---|---|---|---|---|---|---
ALL | 640 | 0.4340 | 0.4490 | +0.0149 [-0.0923, +0.1282] | 0.818 | no
ghana | 116 | 0.3379 | 0.2309 | -0.1070 [-0.1403, -0.0710] | 0.000 | yes
held-out | 257 | 0.5154 | 0.6263 | +0.1109 [-0.1240, +0.3592] | 0.407 | no
seen:hausa | 45 | 0.4305 | 0.3588 | -0.0718 [-0.1171, -0.0300] | 0.001 | yes
seen:idoma | 42 | 0.4167 | 0.5645 | +0.1478 [-0.1449, +0.6080] | 0.690 | no
seen:igbo | 45 | 0.3955 | 0.3368 | -0.0586 [-0.1210, +0.0090] | 0.080 | no
seen:ijaw | 45 | 0.4120 | 0.4004 | -0.0116 [-0.0448, +0.0188] | 0.490 | no
seen:swahili | 45 | 0.3252 | 0.2408 | -0.0844 [-0.1250, -0.0429] | 0.000 | yes
seen:yoruba | 45 | 0.3885 | 0.3027 | -0.0858 [-0.1400, -0.0382] | 0.000 | yes

### Ghana sub-accents (speakers are very few: read the intervals, not the ranks)

accent | clips | speakers | WER zero-shot [95% CI] | WER lora [95% CI] | paired difference [95% CI]
---|---|---|---|---|---
twi | 58 | 6 | 0.2851 [0.2081, 0.3731] | 0.1746 [0.1420, 0.2142] | -0.1105 [-0.1696, -0.0596]
akan | 26 | 4 | 0.3164 [0.2718, 0.3589] | 0.2171 [0.1436, 0.2773] | -0.0993 [-0.1282, -0.0588]
akan (fante) | 32 | 3 | 0.4557 [0.3359, 0.7313] | 0.3485 [0.3069, 0.5970] | -0.1072 [-0.1379, -0.0234]

## Reading it
- Zero-shot Whisper is not equally good for every accent: accents with no AfriSpeech training clips score
  0.5154 [0.4126, 0.6408] against 0.3750 [0.3421, 0.4098] for seen accents. The best-to-worst group gap is
  0.1903 [0.1228, 0.3445] (held-out vs swahili).
- Fine-tuning (E3) helps the accents it was trained on and Swahili, with paired differences that exclude zero:
  ghana -0.1070 [-0.1403, -0.0710], hausa -0.0718, yoruba -0.0858, swahili -0.0844. It does not help overall
  (+0.0149 [-0.0923, +0.1282]), and the gap WIDENS to 0.3954 [0.2470, 0.7629] (held-out vs ghana), because held-out
  accents get worse on average (0.6263, interval [0.4000, 0.8659]). The held-out rise is driven by repetition loops
  (17 loop clips; without them held-out moves 0.4161 -> 0.4048, evidence/e3-640-compare.txt). Idoma behaves the
  same way (0.4167 -> 0.5645 with a very wide interval).
- So fine-tuning made the system fairer for Ghanaian speakers and less fair overall. Our target users (Ghana group)
  get the best WER of any group with E3: 0.2309 [0.1840, 0.2823].
- Drug recall intervals are very wide (few drug words per group: Ghana has 11), so we do not compare groups on it.
- Ghana sub-accents: Fante speakers score worst in both runs, but there are only 3 Fante speakers, so this is a hint,
  not a finding.

## Not tested
- English-vs-Twi (Twi ASR) row: waits for T2 (PR #27).
- Speakers' gender and recording conditions are not controlled; groups differ in sentence length and domain mix.
- One training run of E3 (seed 42); a second seed could move the held-out numbers a lot given the loops.

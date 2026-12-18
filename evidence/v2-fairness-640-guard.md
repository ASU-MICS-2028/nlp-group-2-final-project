<!-- V2 on the token-capped re-run (E2G/E3G, PR #66). Run 2026-12-18 by Perfect (English ASR). Command (from src/): python -m evaluation.fairness --run zero-shot=../evidence/e2-640-zeroshot-guard.csv --run lora=../evidence/e3-640-lora-guard.csv --by group --heldout held-out --speakers ../evidence/e1-640-speakers.csv --terms evaluation/medical_terms.csv --out ../evidence/v2-fairness-640-guard.md. Bootstrap over speakers, seed 42. One run per model; no model was run for this table. -->
# V2 fairness table

Inputs: zero-shot=e2-640-zeroshot-guard.csv, lora=e3-640-lora-guard.csv. Grouped by `group`. Bootstrap: 2000 resamples, seed 42. WER/CER use ADR-6 normalisation (numbers not converted). Bootstrap items are SPEAKERS (all clips of a speaker re-drawn together).

### zero-shot

group | clips | speakers | ref words | WER [95% CI] | CER [95% CI] | drug recall [95% CI]
---|---|---|---|---|---|---
ghana | 116 | 13 | 1823 | 0.3379 [0.2749, 0.4003] | 0.1966 [0.1584, 0.2328] | 0.3636 [0.0000, 0.7273]
held-out (held out) | 257 | 62 | 4113 | 0.4761 [0.4071, 0.5522] | 0.2611 [0.2131, 0.3148] | 0.4810 [0.3509, 0.6143]
seen:hausa | 45 | 28 | 655 | 0.4305 [0.3354, 0.5312] | 0.2590 [0.1839, 0.3519] | 0.4118 [0.2000, 0.6000]
seen:idoma | 42 | 16 | 636 | 0.4167 [0.3055, 0.5357] | 0.2086 [0.1527, 0.2746] | 0.1667 [0.0000, 0.4286]
seen:igbo | 45 | 35 | 665 | 0.3955 [0.3055, 0.5071] | 0.2066 [0.1613, 0.2593] | 0.0000 [0.0000, 0.0000]
seen:ijaw | 45 | 16 | 517 | 0.4120 [0.3222, 0.5071] | 0.2114 [0.1602, 0.2636] | 0.0000 [0.0000, 0.0000]
seen:swahili | 45 | 28 | 735 | 0.3252 [0.2626, 0.3967] | 0.1772 [0.1307, 0.2358] | 0.8000 [0.0000, 1.0000]
seen:yoruba | 45 | 39 | 641 | 0.3885 [0.3026, 0.4854] | 0.2212 [0.1675, 0.2827] | 0.2500 [0.0000, 1.0000]
ALL | 640 | 237 | 9785 | 0.4175 [0.3821, 0.4564] | 0.2302 [0.2062, 0.2572] | 0.4275 [0.3252, 0.5329]

Best-to-worst WER gap (groups with 5+ clips): held-out 0.4761 - seen:swahili 0.3252 = 0.1509 [0.1147, 0.2759]. The same two groups came out best and worst in 25% of resamples. The gap leans high (best and worst are picked on the same data), so read it with the interval.

Seen accents WER 0.3750 [0.3421, 0.4098]; held-out accents WER 0.4761 [0.4071, 0.5522]

### lora

group | clips | speakers | ref words | WER [95% CI] | CER [95% CI] | drug recall [95% CI]
---|---|---|---|---|---|---
ghana | 116 | 13 | 1823 | 0.2309 [0.1840, 0.2823] | 0.0942 [0.0702, 0.1243] | 0.2727 [0.0000, 0.6435]
held-out (held out) | 257 | 62 | 4113 | 0.5018 [0.3707, 0.6425] | 0.2454 [0.1705, 0.3337] | 0.4051 [0.2537, 0.5570]
seen:hausa | 45 | 28 | 655 | 0.3588 [0.2582, 0.4644] | 0.1949 [0.1200, 0.2909] | 0.4118 [0.2000, 0.6667]
seen:idoma | 42 | 16 | 636 | 0.3852 [0.2534, 0.5078] | 0.2062 [0.1148, 0.2960] | 0.4167 [0.0000, 0.6667]
seen:igbo | 45 | 35 | 665 | 0.3368 [0.2543, 0.4366] | 0.1700 [0.1211, 0.2348] | 0.0000 [0.0000, 0.0000]
seen:ijaw | 45 | 16 | 517 | 0.4004 [0.3133, 0.4914] | 0.1947 [0.1492, 0.2407] | 0.0000 [0.0000, 0.0000]
seen:swahili | 45 | 28 | 735 | 0.2408 [0.1852, 0.2977] | 0.0890 [0.0633, 0.1237] | 0.8000 [0.0000, 1.0000]
seen:yoruba | 45 | 39 | 641 | 0.3027 [0.2304, 0.3785] | 0.1542 [0.1096, 0.2043] | 0.2500 [0.0000, 1.0000]
ALL | 640 | 237 | 9785 | 0.3850 [0.3222, 0.4549] | 0.1852 [0.1494, 0.2294] | 0.3969 [0.2841, 0.5122]

Best-to-worst WER gap (groups with 5+ clips): held-out 0.5018 - ghana 0.2309 = 0.2709 [0.1813, 0.4257]. The same two groups came out best and worst in 48% of resamples. The gap leans high (best and worst are picked on the same data), so read it with the interval.

Seen accents WER 0.3002 [0.2671, 0.3376]; held-out accents WER 0.5018 [0.3707, 0.6425]

### Paired test: lora vs zero-shot (same clips; negative difference = lora has lower WER)

group | clips | WER zero-shot | WER lora | difference [95% CI] | p | significant
---|---|---|---|---|---|---
ALL | 640 | 0.4175 | 0.3850 | -0.0325 [-0.0855, +0.0251] | 0.263 | no
ghana | 116 | 0.3379 | 0.2309 | -0.1070 [-0.1403, -0.0710] | 0.000 | yes
held-out | 257 | 0.4761 | 0.5018 | +0.0258 [-0.0952, +0.1533] | 0.734 | no
seen:hausa | 45 | 0.4305 | 0.3588 | -0.0718 [-0.1171, -0.0300] | 0.001 | yes
seen:idoma | 42 | 0.4167 | 0.3852 | -0.0314 [-0.1450, +0.0973] | 0.596 | no
seen:igbo | 45 | 0.3955 | 0.3368 | -0.0586 [-0.1210, +0.0090] | 0.080 | no
seen:ijaw | 45 | 0.4120 | 0.4004 | -0.0116 [-0.0448, +0.0188] | 0.490 | no
seen:swahili | 45 | 0.3252 | 0.2408 | -0.0844 [-0.1250, -0.0429] | 0.000 | yes
seen:yoruba | 45 | 0.3885 | 0.3027 | -0.0858 [-0.1400, -0.0382] | 0.000 | yes

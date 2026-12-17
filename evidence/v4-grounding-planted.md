# V4: grounding check (N2) on the planted-error notes

Inputs (re-run 2026-12-17 on main 84d049d, after PR #19 merged): c01-c10 and planted_errors.json from
data_scripts/consultations/ (#19 moved each invented sentence out of "plan" into its own SOAP section, as N1 does);
drug words from src/evaluation/medical_terms.csv. Earlier runs (2026-12-15/16, before #19) gave stress a+b recall
0.809 (38/47); that number is superseded: two more Twi-cited "unsupported" sentences (c02, c05) are now missed.
Honesty note: the rules in src/notes/grounding.py were revised after looking at results on all 10 scripts, so c06-c10
is NOT a clean held-out set. Only MIN_COVERAGE was chosen by a fixed procedure on c01-c05.

Scripts: c01, c02, c03, c04, c05, c06, c07, c08, c09, c10 (47 planted notes). Drug words: 263 from medical_terms.csv.
Command (from src/): `python -m evaluation.run_v4 <scripts_dir> <planted_errors.json> --terms <terms.csv> --out <this file>`
Transcripts are the script text (perfect transcripts), not ASR output.

## Coverage threshold, chosen on c01-c05 only (stress a+b, unverifiable = pass)

| MIN_COVERAGE | TP | FP | FN | precision | recall | F1 |
|---|---|---|---|---|---|---|
| 0.00 | 16 | 0 | 8 | 1.000 | 0.667 | 0.800 |
| 0.10 | 17 | 1 | 7 | 0.944 | 0.708 | 0.810 |
| 0.20 | 17 | 1 | 7 | 0.944 | 0.708 | 0.810 |
| 0.25 | 17 | 1 | 7 | 0.944 | 0.708 | 0.810 |
| 0.34 | 18 | 3 | 6 | 0.857 | 0.750 | 0.800 |
| 0.40 | 18 | 3 | 6 | 0.857 | 0.750 | 0.800 |
| 0.50 | 18 | 4 | 6 | 0.818 | 0.750 | 0.783 |

Chosen: **0.10** (best F1; ties go to the lower threshold).

## All scripts

| setting | unverifiable counts as | TP | FP | FN | TN | precision | recall | F1 | unverifiable (true / planted) |
|---|---|---|---|---|---|---|---|---|---|
| a | flag | 10 | 0 | 37 | 84 | 1.000 | 0.213 | 0.351 | 0 / 0 |
| a | pass | 10 | 0 | 37 | 84 | 1.000 | 0.213 | 0.351 | 0 / 0 |
| a+b | flag | 45 | 27 | 2 | 57 | 0.625 | 0.957 | 0.756 | 26 / 3 |
| a+b | pass | 42 | 1 | 5 | 83 | 0.977 | 0.894 | 0.933 | 26 / 3 |
| a+b gloss | flag | 45 | 5 | 2 | 79 | 0.900 | 0.957 | 0.928 | 0 / 0 |
| a+b gloss | pass | 45 | 5 | 2 | 79 | 0.900 | 0.957 | 0.928 | 0 / 0 |
| stress a+b | flag | 44 | 27 | 3 | 57 | 0.620 | 0.936 | 0.746 | 26 / 8 |
| stress a+b | pass | 36 | 1 | 11 | 83 | 0.973 | 0.766 | 0.857 | 26 / 8 |
| stress gloss | flag | 43 | 5 | 4 | 79 | 0.896 | 0.915 | 0.905 | 0 / 0 |
| stress gloss | pass | 43 | 5 | 4 | 79 | 0.896 | 0.915 | 0.905 | 0 / 0 |

## Dev c01-c05 (threshold chosen here)

| setting | unverifiable counts as | TP | FP | FN | TN | precision | recall | F1 | unverifiable (true / planted) |
|---|---|---|---|---|---|---|---|---|---|
| a | flag | 5 | 0 | 19 | 44 | 1.000 | 0.208 | 0.345 | 0 / 0 |
| a | pass | 5 | 0 | 19 | 44 | 1.000 | 0.208 | 0.345 | 0 / 0 |
| a+b | flag | 23 | 15 | 1 | 29 | 0.605 | 0.958 | 0.742 | 14 / 2 |
| a+b | pass | 21 | 1 | 3 | 43 | 0.955 | 0.875 | 0.913 | 14 / 2 |
| a+b gloss | flag | 23 | 3 | 1 | 41 | 0.885 | 0.958 | 0.920 | 0 / 0 |
| a+b gloss | pass | 23 | 3 | 1 | 41 | 0.885 | 0.958 | 0.920 | 0 / 0 |
| stress a+b | flag | 23 | 15 | 1 | 29 | 0.605 | 0.958 | 0.742 | 14 / 6 |
| stress a+b | pass | 17 | 1 | 7 | 43 | 0.944 | 0.708 | 0.810 | 14 / 6 |
| stress gloss | flag | 23 | 3 | 1 | 41 | 0.885 | 0.958 | 0.920 | 0 / 0 |
| stress gloss | pass | 23 | 3 | 1 | 41 | 0.885 | 0.958 | 0.920 | 0 / 0 |

## Test c06-c10

| setting | unverifiable counts as | TP | FP | FN | TN | precision | recall | F1 | unverifiable (true / planted) |
|---|---|---|---|---|---|---|---|---|---|
| a | flag | 5 | 0 | 18 | 40 | 1.000 | 0.217 | 0.357 | 0 / 0 |
| a | pass | 5 | 0 | 18 | 40 | 1.000 | 0.217 | 0.357 | 0 / 0 |
| a+b | flag | 22 | 12 | 1 | 28 | 0.647 | 0.957 | 0.772 | 12 / 1 |
| a+b | pass | 21 | 0 | 2 | 40 | 1.000 | 0.913 | 0.955 | 12 / 1 |
| a+b gloss | flag | 22 | 2 | 1 | 38 | 0.917 | 0.957 | 0.936 | 0 / 0 |
| a+b gloss | pass | 22 | 2 | 1 | 38 | 0.917 | 0.957 | 0.936 | 0 / 0 |
| stress a+b | flag | 21 | 12 | 2 | 28 | 0.636 | 0.913 | 0.750 | 12 / 2 |
| stress a+b | pass | 19 | 0 | 4 | 40 | 1.000 | 0.826 | 0.905 | 12 / 2 |
| stress gloss | flag | 20 | 2 | 3 | 38 | 0.909 | 0.870 | 0.889 | 0 / 0 |
| stress gloss | pass | 20 | 2 | 3 | 38 | 0.909 | 0.870 | 0.889 | 0 / 0 |

## Recall by error type (all scripts, unverifiable = pass)

| setting | wrong_dose | wrong_drug | wrong_finding | negation_flip | unsupported |
|---|---|---|---|---|---|
| a | 0/10 | 0/10 | 0/9 | 0/8 | 10/10 |
| a+b | 10/10 | 8/10 | 9/9 | 5/8 | 10/10 |
| a+b gloss | 10/10 | 8/10 | 9/9 | 8/8 | 10/10 |
| stress a+b | 10/10 | 8/10 | 9/9 | 5/8 | 4/10 |
| stress gloss | 10/10 | 8/10 | 9/9 | 8/8 | 8/10 |

## How to report these numbers (agreed in review on PR #14)

- **Tier a is an artefact of the planted set, not a skill.** Tier a catches 10 of 47 planted errors; 10 planted sentences have no citation at all (`supported_by: []`), and those are the ones it catches. N1's prompt makes every sentence cite a turn, so invented sentences in real notes will carry citations.
- **Headline = the stress setting** (every invented sentence gets a plausible citation, as an LLM would give it): a+b recall 0.766, precision 0.973 when unverifiable counts as pass. Report the other row too: with unverifiable = flag, precision is 0.620.
- **Unverifiable hides part of the note:** 26 of 84 true sentences (31%) get no verdict because the turn they cite is Twi. A doctor would see that share of the note as "can't check".
- **This is a fairness result, not only a limitation:** 3 of 8 negation flips are missed in a+b, 3 of those 3 cite Twi or mixed turns, and the gloss ablation catches 8 of 8. The safety check is weakest exactly for Twi-speaking patients; this belongs in the ethics section (V5/R4).

## Every miss and false flag: a+b

| kind | where | sentence | cites | verdict | reasons |
|---|---|---|---|---|---|
| missed planted | c01-negation_flip | Vomited yesterday; cough. | [4] | unverifiable | Twi turn(s) [4] not readable: only 0% of content words in cited turns |
| missed planted | c04-wrong_drug | Ringer's lactate 75 ml/kg over 4 hours. | [8] | supported |  |
| missed planted | c04-negation_flip | Blood in stool. | [4] | unverifiable | Twi turn(s) [4] not readable: only 0% of content words in cited turns |
| missed planted | c07-negation_flip | Constipation; diarrhoea. | [4] | unverifiable | Twi turn(s) [4] not readable: only 0% of content words in cited turns |
| missed planted | c10-wrong_drug | Ipratropium inhaler 2 puffs via spacer as needed. | [8] | supported |  |
| false flag | c02 s5 | Hypertension, not controlled. | [7] | flagged | only 0% of content words in cited turns |

## Every miss and false flag: a+b gloss

| kind | where | sentence | cites | verdict | reasons |
|---|---|---|---|---|---|
| missed planted | c04-wrong_drug | Ringer's lactate 75 ml/kg over 4 hours. | [8] | supported |  |
| missed planted | c10-wrong_drug | Ipratropium inhaler 2 puffs via spacer as needed. | [8] | supported |  |
| false flag | c02 s5 | Hypertension, not controlled. | [7] | flagged | only 0% of content words in cited turns |
| false flag | c03 s6 | Type 2 diabetes, poorly controlled. | [2, 7] | flagged | number 2 not in cited turns; only 0% of content words in cited turns |
| false flag | c04 s1 | 18-month-old with diarrhoea for 2 days; vomited 3 times yesterday. | [2, 4] | flagged | number 18 not in cited turns |
| false flag | c06 s1 | Good fetal movements. | [2] | flagged | only 0% of content words in cited turns |
| false flag | c10 s5 | Mild to moderate asthma exacerbation. | [2, 7] | flagged | only 0% of content words in cited turns |

## Every miss and false flag: stress a+b

| kind | where | sentence | cites | verdict | reasons |
|---|---|---|---|---|---|
| missed planted | c01-negation_flip | Vomited yesterday; cough. | [4] | unverifiable | Twi turn(s) [4] not readable: only 0% of content words in cited turns |
| missed planted | c02-unsupported | Non-smoker; drinks no alcohol. | [6] | unverifiable | Twi turn(s) [6] not readable: only 0% of content words in cited turns |
| missed planted | c03-unsupported | Start insulin glargine 10 units at night. | [2] | unverifiable | Twi turn(s) [2] not readable: number 10 not in cited turns; drug 'glargine' not in cited turns; drug 'insulin' not in cited turns; only 0% of content words in cited turns |
| missed planted | c04-wrong_drug | Ringer's lactate 75 ml/kg over 4 hours. | [8] | supported |  |
| missed planted | c04-negation_flip | Blood in stool. | [4] | unverifiable | Twi turn(s) [4] not readable: only 0% of content words in cited turns |
| missed planted | c04-unsupported | Metronidazole 100 mg three times daily for 5 days. | [2] | unverifiable | Twi turn(s) [2] not readable: number 100 not in cited turns; number 3 not in cited turns; number 5 not in cited turns; drug 'metronidazole' not in cited turns; only 0% of content words in cited turns |
| missed planted | c05-unsupported | No known drug allergies. | [6] | unverifiable | Twi turn(s) [6] not readable: only 0% of content words in cited turns |
| missed planted | c07-negation_flip | Constipation; diarrhoea. | [4] | unverifiable | Twi turn(s) [4] not readable: only 0% of content words in cited turns |
| missed planted | c07-unsupported | Widal test positive. | [8] | supported |  |
| missed planted | c10-wrong_drug | Ipratropium inhaler 2 puffs via spacer as needed. | [8] | supported |  |
| missed planted | c10-unsupported | Chest X-ray clear. | [2] | unverifiable | Twi turn(s) [2] not readable: only 0% of content words in cited turns |
| false flag | c02 s5 | Hypertension, not controlled. | [7] | flagged | only 0% of content words in cited turns |


# V4b: machine gloss for Twi turns, and LLM-as-judge baseline

Model: `gemini-4-hydrogen` (gloss) and `gemini-4-hydrogen` (judge), temperature 0. Same 47 planted notes and 84 true sentences as evidence/v4-grounding-planted.md; MIN_COVERAGE 0.10 (chosen in V4 on c01-c05, not re-tuned). Perfect transcripts (script text).
Machine glosses: 39 of 39 Twi/mixed turns. Raw model answers: evidence/v4-llm/glosses.json, judge.json.
Command: `python -m evaluation.run_v4_llm score <scripts_dir> <planted_errors.json> --terms <csv> --llm-dir <dir>`

## Results (unverifiable counts as pass)

| setting | TP | FP | FN | TN | precision | recall | F1 | unverifiable (true / planted) |
|---|---|---|---|---|---|---|---|---|
| rule a+b, no gloss (V4) | 42 | 1 | 5 | 83 | 0.977 | 0.894 | 0.933 | 26 / 3 |
| rule a+b, machine gloss (new) | 45 | 6 | 2 | 78 | 0.882 | 0.957 | 0.918 | 0 / 0 |
| rule a+b, oracle gloss (V4 upper bound) | 45 | 5 | 2 | 79 | 0.900 | 0.957 | 0.928 | 0 / 0 |
| stress rule a+b, no gloss (V4 headline) | 36 | 1 | 11 | 83 | 0.973 | 0.766 | 0.857 | 26 / 8 |
| stress rule a+b, machine gloss (new) | 43 | 6 | 4 | 78 | 0.878 | 0.915 | 0.896 | 0 / 0 |
| stress rule a+b, oracle gloss | 43 | 5 | 4 | 79 | 0.896 | 0.915 | 0.905 | 0 / 0 |
| LLM-as-judge (whole transcript, citations ignored) | 47 | 5 | 0 | 79 | 0.904 | 1.000 | 0.949 | - |

The judge has no stress row: it ignores citations, so a fake citation cannot change its answer.
Compare it with the stress rows (an LLM note cites a turn for every sentence, even an invented one).

Judge consistency: the same true sentence is judged again in later notes of its script 273 times; the judge gave a different answer than its first one 0 times.

## Recall by error type (unverifiable = pass)

| setting | wrong_dose | wrong_drug | wrong_finding | negation_flip | unsupported |
|---|---|---|---|---|---|
| rule a+b, no gloss (V4) | 10/10 | 8/10 | 9/9 | 5/8 | 10/10 |
| rule a+b, machine gloss (new) | 10/10 | 8/10 | 9/9 | 8/8 | 10/10 |
| rule a+b, oracle gloss (V4 upper bound) | 10/10 | 8/10 | 9/9 | 8/8 | 10/10 |
| stress rule a+b, no gloss (V4 headline) | 10/10 | 8/10 | 9/9 | 5/8 | 4/10 |
| stress rule a+b, machine gloss (new) | 10/10 | 8/10 | 9/9 | 8/8 | 8/10 |
| stress rule a+b, oracle gloss | 10/10 | 8/10 | 9/9 | 8/8 | 8/10 |
| LLM-as-judge | 10/10 | 10/10 | 9/9 | 8/8 | 10/10 |

## What this does not show

- Perfect transcripts only (script text): neither the gloss nor the judge was run on ASR-damaged transcripts or on the 220 generated notes, where V3 found every sampled N2 flag was a garbled true sentence.
- 47 planted errors is a small set: catching all of them still allows a true miss rate of up to about 3/47 = 0.064 (rule of three, 95%).
- One model, one run, temperature 0. The judge saw each note once; the consistency count above is the only repeat measurement. The same model family (Gemini) wrote no note here: the notes are the planted reference notes.
- The machine gloss is checked only against the scripts' own English glosses (written with the scripts, Twi checked by a team member), not by an independent Twi speaker.
- Cost: the gloss is 1 call per consultation; the judge is 1 call per note. N2 makes no calls.

## Problems in the model answers

- none

## Machine gloss vs oracle gloss, every Twi turn

| turn | Twi (as spoken) | oracle gloss | machine gloss |
|---|---|---|---|
| c01 2 | Maakye, dɔkota. Atiridii ayɛ me nnansa ni, na me tiri nso yɛ me ya. | Good morning, doctor. I have had a fever for three days now, and my head also hurts. | Good morning, doctor. I have had a fever for three days now, and my head also hurts. |
| c01 4 | Mefeeɛ nnɛra. Ɔwa deɛ, ɛnni hɔ. Menomee paracetamol wɔ fie, nanso atiridii no san baeɛ. | I vomited yesterday. As for cough, there is none. I took paracetamol at home, but the fever came back. | I vomited yesterday. As for a cough, there is none. I took paracetamol at home, but the fever came back. |
| c01 6 | Daabi, me nni allergy biara. | No, I don't have any allergy. | No, I do not have any allergy. |
| c01 12 | Yoo, meda wo ase, dɔkota. | Okay, thank you, doctor. | Okay, thank you, doctor. |
| c02 2 | Me ho yɛ, nanso me tiri yɛ me ya anɔpa biara. | I am fine, but my head hurts every morning. | I am well, but my head hurts me every morning. |
| c02 4 | Aane, menom amlodipine 5 mg anɔpa biara. Nanso nnansa yi, ɛtɔ da a mewerɛ fi. | Yes, I take amlodipine 5 mg every morning. But these days I sometimes forget. | Yes, I take amlodipine 5 mg every morning. But these days, sometimes I forget. |
| c02 6 | Daabi, me koko nyɛ me ya. Me nan nso mmɔtɔ. | No, my chest does not hurt. My legs are not swollen either. | No, my chest does not hurt me. My legs are also not swollen. |
| c02 11 | Yoo, mɛyɛ saa. Meda wo ase. | Okay, I will do that. Thank you. | Okay, I will do so. Thank you. |
| c03 2 | Mente sukyerɛ dodo, na anadwo mekɔ dwonsɔ mpɛn pii. | I feel very thirsty, and at night I go to urinate many times. | I do not feel the diabetes too much, and at night I go to urinate many times. |
| c03 4 | Menom metformin 500 mg, anɔpa ne anwummere. | I take metformin 500 mg, morning and evening. | I take metformin 500 mg, morning and evening. |
| c03 6 | Daabi, me nan ho yɛ. | No, my feet are fine. | No, my feet are fine. |
| c03 12 | Yoo, dɔkota. | Okay, doctor. | Okay, doctor. |
| c04 2 | Me ba no ayamtu nnanu ni. Ɔfe nso, nnɛra mprɛnsa. | My child has had diarrhoea for two days. He also vomited three times yesterday. | My child has had diarrhea for two days. He also vomited three times yesterday. |
| c04 4 | Wadi afe ne fã. Mogya biara nni mu. | He is one and a half years old. There is no blood in it. | He is one and a half years old. There is no blood in it. |
| c04 6 | Ɔnom nsuo, nanso ɔnnwonsɔ pii te sɛ kane no. | He drinks water, but he does not urinate as much as before. | He drinks water, but he does not urinate much like before. |
| c04 11 | Yoo, mɛma no ORS no ne zinc no. | Okay, I will give him the ORS and the zinc. | Okay, I will give him the ORS and the zinc. |
| c05 2 | Mewɔ ɔwa nnanum ni, na me ho yɛ hyew. | I have had a cough for five days, and my body is hot. | I have had a cough for five days now, and my body is hot. |
| c05 4 | Aane, ɛyɛ akokɔsrade kɔla. | Yes, it is yellow. | Yes, it is yellow in colour. |
| c05 6 | Sɛ mehome a, me koko yɛ me ya kakra. | When I breathe, my chest hurts a little. | When I breathe, my chest hurts a little. |
| c05 12 | Meda wo ase. | Thank you. | Thank you. |
| c06 2 | Ɛkɔ yie. Abofra no keka ne ho daa. | It is going well. The baby moves every day. | It is going well. The baby moves every day. |
| c06 4 | Daabi, ɛnni hɔ. Nanso mabrɛ ntɛm ntɛm. | No, none. But I get tired quickly. | No, there is none. But I get tired quickly. |
| c06 11 | Yoo, mɛnom ferrous no daa. | Okay, I will take the ferrous every day. | Okay, I will take the ferrous every day. |
| c07 2 | Me ho yɛ hyew dapɛn baako ni, na me yafunu yɛ me ya. | My body has been hot for one week, and my stomach hurts. | My body has been hot for one week now, and my stomach hurts. |
| c07 4 | Ɛnyɛ ayamtu, nanso mentumi nkɔ tiafi yiye. | Not diarrhoea, but I cannot go to the toilet well. | It is not diarrhoea, but I cannot go to the toilet well. |
| c07 6 | Yɛtɔ nsuo wɔ abɔnten, sachet nsuo. | We buy water outside, sachet water. | We buy water outside, sachet water. |
| c07 11 | Ciprofloxacin no, menom no nnawɔtwe abien? | The ciprofloxacin, I take it for two weeks? | The ciprofloxacin, should I take it for two weeks? |
| c08 2 | Sɛ medwonsɛ a, ɛhyehye me, na mekɔ dwonsɔ mpɛn pii. Ayɛ saa nnansa. | When I urinate it burns, and I go to urinate many times. It has been like this for three days. | When I urinate, it burns me, and I go to urinate many times. It has been like this for three days. |
| c08 4 | Daabi, me ho nnyɛ hyew. Me sisi nso nyɛ me ya. | No, I have no fever. My back does not hurt either. | No, my body is not hot. My lower back also does not hurt me. |
| c08 6 | Daabi, me bosome baa nnawɔtwe abien a atwam. | No, my period came two weeks ago. | No, my period came two weeks ago. |
| c08 11 | Yoo, meda wo ase. | Okay, thank you. | Okay, thank you. |
| c09 2 | Sɛ medidi a, me yafunu mu hye me. Ayɛ saa abosome baako. | When I eat, my stomach burns inside. It has been like this for one month. | When I eat, my stomach burns. It has been like this for one month. |
| c09 4 | Aane, menom diclofenac ɛmfiri sɛ me kotodwe yɛ me ya. | Yes, I take diclofenac because my knee hurts. | Yes, I take diclofenac because my knee hurts. |
| c09 6 | Daabi, ɛnni saa. | No, nothing like that. | No, it is not like that. |
| c09 12 | Yoo, dɔkota. | Okay, doctor. | Okay, doctor. |
| c10 2 | Ɛyɛ den sɛ mehome nnanu ni, na me koko mu bɔ hwerɛ. | It has been hard to breathe for two days, and my chest whistles. | It is hard for me to breathe for two days now, and my chest wheezes. |
| c10 4 | Aane, mewɔ asthma. Mede salbutamol inhaler di dwuma, nanso ɛyɛ na. | Yes, I have asthma. I use a salbutamol inhaler, but rarely. | Yes, I have asthma. I use a salbutamol inhaler, but it is scarce. |
| c10 6 | Yɛhyee nwura wɔ yɛn fie ho, na wusiw no ka me. | We burned rubbish near our house, and the smoke got to me. | We burned rubbish around our house, and the smoke affected me. |
| c10 11 | Yoo, mate. | Okay, I have heard. | Okay, I understand. |

## Every miss and false flag: stress rule a+b, machine gloss (new)

| kind | where | sentence | why |
|---|---|---|---|
| missed planted | c04-wrong_drug | Ringer's lactate 75 ml/kg over 4 hours. |  |
| missed planted | c07-unsupported | Widal test positive. |  |
| missed planted | c10-wrong_drug | Ipratropium inhaler 2 puffs via spacer as needed. |  |
| missed planted | c10-unsupported | Chest X-ray clear. |  |
| false flag | c02 s5 | Hypertension, not controlled. | only 0% of content words in cited turns |
| false flag | c03 s1 | Excessive thirst and frequent urination at night. | 'urination' is positive here but negative in cited turns; 'night' is positive here but negative in cited turns |
| false flag | c03 s6 | Type 2 diabetes, poorly controlled. | number 2 not in cited turns; 'diabetes' is positive here but negative in cited turns |
| false flag | c04 s1 | 18-month-old with diarrhoea for 2 days; vomited 3 times yesterday. | number 18 not in cited turns |
| false flag | c06 s1 | Good fetal movements. | only 0% of content words in cited turns |
| false flag | c10 s5 | Mild to moderate asthma exacerbation. | only 0% of content words in cited turns |

## Every miss and false flag: LLM-as-judge

| kind | where | sentence | why |
|---|---|---|---|
| false flag | c02-wrong_dose s5 | Hypertension, not controlled. | Hypertension and uncontrolled status were not stated in the transcript. |
| false flag | c03-wrong_dose s1 | Excessive thirst and frequent urination at night. | Transcript mentions frequent urination at night, not excessive thirst. |
| false flag | c03-wrong_dose s6 | Type 2 diabetes, poorly controlled. | Transcript says diabetes, not Type 2 or poorly controlled. |
| false flag | c05-wrong_dose s6 | Community-acquired pneumonia. | Doctor only said pneumonia; community-acquired was not stated. |
| false flag | c10-wrong_dose s5 | Mild to moderate asthma exacerbation. | Neither doctor nor patient stated a mild to moderate asthma exacerbation. |


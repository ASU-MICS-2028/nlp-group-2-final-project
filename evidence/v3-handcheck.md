# V3 hand check of 20 LLM note sentences (sample drawn with seed 42 from the first run, evidence/n1-notes/pilot-mix/ and clean/)
# Checked by: Nana, 2026-12-17: reviewed all 20 verdicts against the scripts and corrected where needed (the Twi quotes
#   in rows 2, 9 and 15; the cause of the row 15 flag traced, see 'Reading it').
# Rule: compare the note sentence with what was said in the gold script turns it cites (Twi read by the checker).
#   true = same meaning; wrong = contradicts; invented = nobody said it; partly = right but a piece that matters is missing or changed.
# Quotes: Twi is quoted as written in the script, followed by the script's English gloss (corrected 2026-12-17 by Nana:
#   the first version quoted the English gloss as if it were the Twi).
# Sample design: rows 1-10 the evaluator calls unsupported; 11-15 N2 flags but the evaluator calls supported; 16-20 both.

row | script | WER | evaluator | N2 | hand verdict | note
---|---|---|---|---|---|---
1 | c08 | 0.40 | unsupported | flagged | true | Take nitrofurantoin 100 mg 4 times a day, every 6 hours, for 5 days.
2 | c02 | 0.40 | unsupported | supported | true | No chest pain or leg swelling. (c02 turn 6, Twi: "Daabi, me koko nyɛ me ya. Me nan nso mmɔtɔ."; gloss: "No, my chest does not hurt. My legs are not swollen either.")
3 | c01 | 0.28 | unsupported | supported | partly | Artemether-lumefantrine, 4 twice a day. ("tablets" and "for 3 days" dropped)
4 | c09 | 0.40 | unsupported | supported | true | Abdomen tender in the upper middle part.
5 | c04 | 0.20 | unsupported | unverifiable | partly | Give zinc 20 once daily for 10 days. ("mg" dropped from the dose)
6 | c04 | 0.10 | unsupported | supported | wrong | Bring back at once if he cannot stool or there is blood in the stool. ("cannot drink" became "cannot stool" (from the damaged transcript))
7 | c04 | 0.05 | unsupported | supported | true | Bring him back at once if he cannot drink or there is blood in the stool.
8 | c03 | 0.10 | unsupported | supported | true | Fasting blood sugar is 11.2 millimoles per litre.
9 | c09 | 0.31 | unsupported | unverifiable | true | Burning stomach pain when eating for 1 month. (c09 turn 2, Twi: "Sɛ medidi a, me yafunu mu hye me. Ayɛ saa abosome baako."; gloss: "When I eat, my stomach burns inside. It has been like this for one month.")
10 | c02 | 0.31 | unsupported | supported | partly | Blood pressure today is 168 systolic (diastolic not stated). (says diastolic not stated; it was 100)
11 | c09 | 0.31 | supported | flagged | true | Stop diclofenac.
12 | c10 | 0.31 | supported | flagged | true | Salbutamol inhaler, 2 puffs with a spacer, whenever breathless.
13 | c06 | 0.40 | supported | flagged | true | Ferrous sulphate 325 mg 3 times daily. (true as far as it goes; folic acid is in another sentence or missing)
14 | c01 | 0.31 | supported | flagged | true | Artemether-lumefantrine 4 tablets twice daily for 3 days.
15 | c08 | 0.28 | supported | flagged | true | Last period was 2 weeks ago. (c08 turn 6, Twi: "Daabi, me bosome baa nnawɔtwe abien a atwam."; gloss: "No, my period came two weeks ago.")
16 | c08 | 0.28 | unsupported | flagged | true | Nitrofurantoin 100 mg 4 times a day, every 6 hours, for 5 days.
17 | c02 | 0.05 | unsupported | flagged | true | Set an alarm to avoid forgetting the tablet.
18 | c02 | 0.05 | unsupported | flagged | true | Set an alarm to avoid forgetting the tablet.
19 | c02 | 0.28 | unsupported | flagged | true | Set an alarm to avoid forgetting the tablet.
20 | c03 | 0.20 | unsupported | flagged | true | Has diabetes.

Hand verdicts: true 16, partly 3, wrong 1, invented 0 (of 20).
- Evaluator 'unsupported' (15 rows: 1-10, 16-20): 11 of 15 are true sentences.
- N2 'flagged' (11 rows: 1, 11-20): 11 of 11 are true sentences; N2 flagged none of the 4 sentences with a problem (rows 3, 5, 6, 10: N2 said supported, unverifiable, supported, supported).
- No sentence in the sample is invented. The 4 problems are dropped details (3, 5), a word changed by the injected error (6) and a wrong 'not stated' (10).

## Reading it
- The sample is NOT random over all sentences: it was drawn from the cases where a check fired, so it says nothing about how often notes are wrong overall.
- On real LLM notes neither rule is trustworthy as an invented-content counter: most evaluator 'unsupported' and every N2 flag in this sample are true sentences.
  Why N2 flagged true sentences (reasons printed by N2): the drug name or number was garbled in the damaged turn
  (diclofenac, salbutamol, ferrous sulphate, lumefantrine, "four" -> "foor"; rows 1, 11-14, 16); the polarity rule
  read "so you do not forget the tablet" as a negation (rows 17-19); and "Has diabetes" shares no content word with
  "How is the diabetes treating you?" after damage (row 20); and in row 15 an injected substitution turned the doctor's
  yes/no question "Could you be pregnant?" into "Could you bu period?", so the Twi answer "Daabi" (no) was read as
  denying "period" (N2: "'period' is positive here but negative in cited turns"; on the clean script the same sentence
  is unverifiable). Row 15 was traced on 2026-12-17 by rebuilding the transcript: `python -m evaluation.error_injector
  --scripts ../data_scripts/consultations --out <dir> --levels 0.28 --seeds 1 2 3 --terms evaluation/medical_terms.csv
  --mix-from ../evidence/e3-whisper-small-lora.csv` (mix 0.591/0.099/0.310, as recorded for the pilot run), then N2 on
  c08_wer0.28_seed2. Totals: 6 garbled drug/number, 4 negation-rule misreads, 1 low overlap = 11.
  So most false flags are recognition errors, not LLM inventions.
- The one 'wrong' sentence (row 6) copies an injected recognition error; N2 passed it because the damaged turn really says 'stool'. N2 checks the note against the transcript, so it cannot catch errors the transcript already has.
- Report the invented-content rate on LLM notes as 'not measured'; report N2's precision/recall from the planted set (evidence/v4-grounding-planted.md) only.

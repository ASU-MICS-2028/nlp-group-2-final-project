# 4. Ethical analysis

Owner: Opei · Page budget: 0.75 · Status: draft 2 (2026-12-17; only the Twi ASR slot waits for T2). Result slots in [square brackets] are filled only
from the evidence/ files named next to them.

Every claim cites a source we read or an evidence file. Results stay TBD until they exist.

## Fairness across accents and languages

Speech recognition is not equally good for everyone (§2), so we measured the gap. Zero-shot Whisper's best-to-worst
accent-group gap is 0.19 WER [0.12, 0.34], and accents with no
AfriSpeech training data score 0.52 [0.41, 0.64] against 0.38 [0.34, 0.41] for the rest (evidence/v2-fairness.md).
Fine-tuning cut Ghanaian speakers' WER from 0.34 to 0.23, but the gap's point estimate doubled to 0.40 [0.25, 0.76]
because held-out accents moved from 0.52 to 0.63, a change our 62 held-out speakers cannot separate from zero. Twi still has WER 0.449 after fine-tuning, and Whisper cannot transcribe it at all (WER 6.62;
evidence/t2-t3-twi-asr.txt). Downstream, the grounding check cannot verify 31% of true
note sentences because they cite Twi, while all three negation flips it misses cite Twi or mixed turns
(evidence/v4-grounding-planted.md). A system that looks fair on English measures can still fail Twi-speaking patients,
so we report Twi separately and never fold it into one average.

## Invented content and patient safety

A note that states something the patient never said is worse than a note with a gap. 38% of Whisper's invented phrases were judged
harmful in one study (Koenecke et al., 2024), and our note-writing LLM adds a second source of invention. At WER 0.43 only 46% [41%, 53%] of checkable facts remain readable
(evidence/x3-fact-survival-measured-mix.txt), and we could not measure an invented-content rate on real notes (§3.7). If the check flagged every sentence it cannot read, recall would rise to 0.94
but 32% of true sentences would be flagged, almost all because they cite Twi. A check that misses wrong doses, or flags so much that doctors stop reading, is not a safety net.

## Accountability and automation bias

Clinicians using decision support followed its wrong advice more often than those without it (risk ratio 1.26), more so
under time pressure (Goddard, Roudsari and Wyatt, 2012), as in a busy clinic. Our response is limited: every note is a draft, unsupported sentences are shown, not hidden, each sentence
links to the turns behind it, and the doctor, not the system, signs the note.

## Privacy, consent, licences and data sovereignty

All consultations are fictional and we recorded no one (ADR-9). The note generator and the web app send text or practice audio to the free Gemini tier, whose provider may
use inputs (Google's pricing page); real consultations could not use this route. We follow UGSpeechData's stricter licence (CC BY-NC-ND 4.0), so our fine-tuned Twi adapter stays private; AfriSpeech-200 is CC BY-NC-SA 4.0 (evidence/DATA-LICENCE.md). Twi technology should be built with Twi-speaking communities (Nekoto et al., 2020).

## Sources for this section (opened and checked 2026-12-15, abstract or relevant passage)
- Koenecke et al. (2020), Racial disparities in automated speech recognition, PNAS 117(14).
- Koenecke et al. (2024), Careless Whisper: Speech-to-Text Hallucination Harms, ACM FAccT (arXiv:2402.08021).
- Goddard, Roudsari and Wyatt (2012), Automation bias: a systematic review of frequency, effect mediators, and
  mitigators, JAMIA 19(1):121-127 (https://pmc.ncbi.nlm.nih.gov/articles/PMC3240751).
- Nekoto et al. (2020), Participatory Research for Low-resourced Machine Translation: A Case Study in African
  Languages, Findings of EMNLP (https://aclanthology.org/2020.findings-emnlp.195).
- Google AI for Developers, Gemini API pricing page (free tier: "Used to improve our products: Yes"), read 2026-12-15.

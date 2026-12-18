# 4. Ethical analysis

Owner: Opei · Page budget: 0.75 · Status: final (2026-12-18; all slots filled, Twi from evidence/t2-t3-twi-asr.txt). Result slots in [square brackets] are filled only
from the evidence/ files named next to them.

Every claim cites a source we read or an evidence file. Results stay TBD until they exist.

## Fairness across accents and languages

Speech recognition is not equally good for everyone (§2), so we measured the gap. Zero-shot Whisper's best-to-worst
accent-group gap is 0.190 WER [0.123, 0.345], and accents with no
AfriSpeech training data score 0.515 [0.413, 0.641] against 0.375 [0.342, 0.410] for the rest (evidence/v2-fairness.md).
Fine-tuning cut Ghanaian speakers' WER from 0.338 to 0.231, but the gap's point estimate doubled to 0.395 [0.247, 0.763]
because held-out accents moved from 0.515 to 0.626, a change our 62 held-out speakers cannot separate from zero. Twi WER is still 0.449 after fine-tuning (evidence/t2-t3-twi-asr.txt). The grounding check reads 31% of true note sentences only through a machine translation of Twi (§3.5). A system that looks fair on English measures can still fail Twi-speaking patients,
so we report Twi separately and never fold it into one average.

## Invented content and patient safety

A note that states something the patient never said is worse than a note with a gap. 38% of Whisper's invented phrases were judged
harmful in one study (Koenecke et al., 2024), and our note-writing LLM adds a second source of invention. At WER 0.43 only 46% [41%, 53%] of checkable facts remain readable
(evidence/x3-fact-survival-measured-mix.txt), and we could not measure an invented-content rate on real notes (§3.7).
A check that misses wrong doses, or flags so much that doctors stop reading, is not a safety net.

## Accountability and automation bias

Clinicians using decision support followed its wrong advice more often than those without it (risk ratio 1.26), more so
under time pressure (Goddard, Roudsari and Wyatt, 2012), as in a busy clinic. So every note is a draft, flags are shown, each sentence links to its turns, and the doctor signs the note.

## Privacy, consent, licences and data sovereignty

All consultations are fictional and we recorded no one (ADR-9). Our free Gemini tier may use its inputs (Google's
pricing page), so real consultations could not use this route. We follow UGSpeechData's stricter licence (CC BY-NC-ND 4.0), so our fine-tuned Twi adapter stays private; AfriSpeech-200 is CC BY-NC-SA 4.0 (evidence/DATA-LICENCE.md). Twi technology should be built with Twi-speaking communities (Nekoto et al., 2020).

## Sources for this section (opened and checked 2026-12-15, abstract or relevant passage)
- Koenecke, A., et al. (2020). Racial disparities in automated speech recognition. *PNAS*, 117(14).
- Koenecke, A., et al. (2024). Careless Whisper: Speech-to-text hallucination harms. *Proceedings of ACM FAccT 2024*. https://arxiv.org/abs/2402.08021
- Goddard, K., Roudsari, A., & Wyatt, J. C. (2012). Automation bias: A systematic review of frequency, effect mediators, and mitigators. *JAMIA*, 19(1), 121–127. https://pmc.ncbi.nlm.nih.gov/articles/PMC3240751
- Nekoto, W., et al. (2020). Participatory research for low-resourced machine translation: A case study in African languages. *Findings of EMNLP 2020*. https://aclanthology.org/2020.findings-emnlp.195
- Google AI for Developers. (2026). Gemini API pricing page (free tier: "Used to improve our products: Yes"), read 2026-12-17. https://ai.google.dev/gemini-api/docs/pricing

# 4. Ethical analysis

Owner: Opei · Page budget: 0.75 · Status: draft 3 (2026-12-18; every slot filled, the Twi ASR slot from T2/T3), checked by: nobody yet. Result slots in [square brackets] are filled only
from the evidence/ files named next to them.

Every claim cites a source we read or an evidence file. Results stay TBD until they exist.

## Fairness across accents and languages

Speech recognition is not equally good for everyone: five commercial systems made almost twice as many errors for
Black American speakers as for white speakers (average WER 0.35 vs 0.19; Koenecke et al., 2020). Our setting
carries the same risk along accent and language lines, so we measured it rather than assumed it: the best-to-worst
accent-group gap of zero-shot Whisper on our 640-clip test set is 0.19 WER [0.12, 0.34], and accents with no
AfriSpeech training data score 0.52 [0.41, 0.64] against 0.38 [0.34, 0.41] for the rest (evidence/v2-fairness.md;
intervals re-draw speakers). Fine-tuning cut Ghanaian speakers' WER from 0.34 to 0.23, but the gap's point estimate
doubled to 0.40 [0.25, 0.76] because held-out accents moved from 0.52 to 0.63 (a change our 62 held-out speakers
cannot separate from zero: [-0.12, +0.36]). A model can become fairer for its target users while possibly becoming
less fair for everyone else, and a small test set may not be able to tell. Twi speech still has WER 0.449 (CER 0.151) after fine-tuning, while Whisper, the model the English side uses, cannot transcribe Twi at all (WER 6.62; evidence/t2-t3-twi-asr.txt). The Twi and English test sets differ, so these numbers are not a direct comparison. A further gap sits in the
evaluation itself: 41 of our 124 gold facts come from Twi or mixed turns, and an English word match cannot check
them at all (evidence/x3-fact-survival.txt). The same gap appears in our safety layer: the grounding check cannot verify 26 of 84 true
note sentences (31%) because the turn they cite is Twi, and all 3 negation flips it misses cite Twi or mixed turns
(evidence/v4-grounding-planted.md). A system that looks fair on English measures can still fail the patients who
speak Twi, so we report Twi results separately and never fold them into one average.

## Invented content and patient safety

We argue that a note which states something the patient never said is worse than a note with a gap. Whisper itself invented whole
phrases in roughly 1% of transcriptions in one study, and 38% of those inventions were judged harmful (Koenecke et
al., 2024). Our pipeline adds a second source of invention, the note-writing LLM. We therefore measure both: how many
gold facts survive as transcription gets worse (at the 0.43 WER our zero-shot Whisper reached on our 640-clip AfriSpeech test set, with the
error mix it really makes, only 46% [41%, 53%] of the checkable facts are still readable; evidence/x3-fact-survival-measured-mix.txt), how many note sentences nothing supports, and how many planted errors the grounding check catches. The second of
these we could not measure on real notes: our automatic evaluator calls 35% of sentences unsupported even in notes
from clean transcripts, mostly true advice missing from our short gold-fact list, and a 20-sentence check (AI-checked,
reviewed by a team member) found no invented sentence (evidence/n1-llm-notes-scored.txt, evidence/v3-handcheck.md),
so we report no invented-content rate. On planted errors, where every invented sentence carries a plausible citation
as an LLM would give it, the check catches 36 of 47 (recall 0.77) with 1 false flag among 84 true sentences when
sentences it cannot read pass; if they are flagged instead, recall rises to 0.94 but 27 of 84 true sentences (32%)
are flagged, almost all because they cite Twi (evidence/v4-grounding-planted.md). A flag that misses wrong doses, or flags
so many true sentences that doctors stop reading flags, does not make the system safe.

## Accountability and automation bias

Clinicians using decision support followed its wrong advice more often than those without it (risk ratio 1.26), and
workload and time pressure made this worse (Goddard, Roudsari and Wyatt, 2012). A busy outpatient clinic is exactly
that setting. Our design response is limited and we say so: every note is a draft, unsupported sentences are shown,
not hidden, and each sentence links to the turns behind it so a doctor can check it quickly. The doctor, not the
system, signs the note.

## Privacy, consent, licences and data sovereignty

All consultations are fictional scripts we wrote; no patient data was used. We recorded no one: the test transcripts
are our fictional scripts with simulated recognition errors (ADR-9). The project website's Record button sends a
visitor's short practice recording to the same free Gemini tier to be written out; the page warns against recording
real patients, and we store nothing. If the note model is a free cloud API, the
provider may use its inputs (Google's pricing page says so for the free Gemini tier). Our note generator sends
transcripts to that tier, which is acceptable only because every script is fictional: real consultations, as audio
or as transcripts, could not use this route. The training data carries conditions we respect: AfriSpeech-200 is CC BY-NC-SA 4.0
(evidence/DATA-LICENCE.md), and the two official UGSpeechData records disagree (CC BY 4.0 vs CC BY-NC-ND 4.0), so we
follow the stricter one, which makes sharing a fine-tuned Twi model a grey area (evidence/DATA-LICENCE.md). Finally, Twi speech
technology should be built with Twi-speaking communities, not only about them; participatory projects such as
Masakhane show this is practical for African languages (Nekoto et al., 2020).

## Sources for this section (opened and checked 2026-12-15, abstract or relevant passage)
- Koenecke et al. (2020), Racial disparities in automated speech recognition, PNAS 117(14).
- Koenecke et al. (2024), Careless Whisper: Speech-to-Text Hallucination Harms, ACM FAccT (arXiv:2402.08021).
- Goddard, Roudsari and Wyatt (2012), Automation bias: a systematic review of frequency, effect mediators, and
  mitigators, JAMIA 19(1):121-127 (https://pmc.ncbi.nlm.nih.gov/articles/PMC3240751).
- Nekoto et al. (2020), Participatory Research for Low-resourced Machine Translation: A Case Study in African
  Languages, Findings of EMNLP (https://aclanthology.org/2020.findings-emnlp.195).
- Google AI for Developers, Gemini API pricing page (free tier: "Used to improve our products: Yes"), read 2026-12-15.

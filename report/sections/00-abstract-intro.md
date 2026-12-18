# Abstract and introduction

Owner: Nana · Page budget: 0.5 · Status: draft 1 (2026-12-17), checked by: nobody yet

Every claim cites a source we read or an evidence file. Results stay TBD until they exist.

For page 1 of the PDF (under the title):
- Code: https://github.com/ASU-MICS-2028/nlp-group-2-final-project
- Live web app: https://nlp-group-2-final-project.vercel.app/ (try a consultation, damage the transcript, see the note checked; evidence/i4-live-check.md)

## Abstract
Ghanaian clinic records are written in English, but patients often speak Twi, accented English or both. We study whether a speech-to-note pipeline can produce a faithful English SOAP note from such consultations, and how evenly it serves different speakers. On 640 AfriSpeech-200 test clips, Whisper-small reaches a word error rate (WER) of 0.434 zero-shot; a LoRA fine-tune on 360 clips from six accents lowers WER on those accents from 0.373 to 0.284 while WER on 36 held-out accents rises from 0.515 to 0.626, though not significantly once speakers are re-drawn, with no overall change we can distinguish from zero. For Twi, Whisper-small cannot transcribe at all (WER 6.62), the MMS-1b-all Akan adapter reaches WER 0.587 on 500 UGSpeechData clips from 82 unseen speakers, and fine-tuning the adapter lowers it to 0.449 [0.417, 0.486]. Injecting errors at our measured WERs into ten fictional bilingual consultations, fact recall of Gemini-generated notes falls from 0.76 on clean transcripts to 0.63 [0.58, 0.68] at WER 0.43. A grounding check that verifies each note sentence against the turns it cites catches planted errors with precision 0.973 and recall 0.766, but cannot judge the 31% of correct sentences that rest on Twi, so the safety net is weakest for Twi-speaking patients.

## Introduction
In a Ghanaian outpatient clinic the consultation ends with a note in English, but the conversation behind it is often not in English: the patient describes the fever in Twi, answers a question with "daabi" ("no"), or switches language mid-sentence. A system that drafts the note could give the doctor time back, but only if it hears local speech correctly and every sentence was actually said (§1).

We ask three questions. **RQ1 (accuracy):** how much does fine-tuning reduce recognition errors for accented English and Twi? **RQ2 (fairness):** how large are the gaps between accents, between English and Twi, and on accents never seen in training? **RQ3 (safety):** how do recognition errors carry into the note, and how many unsupported sentences can an automatic check catch? Every number in this report traces to a file in the repository's evidence/ folder or a row in experiments/log.md.

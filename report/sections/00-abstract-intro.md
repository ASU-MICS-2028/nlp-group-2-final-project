# Abstract and introduction

Owner: Nana · Page budget: 0.5 · Status: draft 1 (2026-12-17), checked by: nobody yet

Every claim cites a source we read or an evidence file. Results stay TBD until they exist.

For page 1 of the PDF (under the title):
- Code: https://github.com/ASU-MICS-2028/nlp-group-2-final-project
- Live web app: https://nlp-group-2-final-project.vercel.app/ (try a consultation, damage the transcript, see the note checked; evidence/i4-live-check.md)

## Abstract
In Ghanaian outpatient clinics the record is written in English, but patients often speak Twi, accented English or a mix of both. We study whether a speech-to-note pipeline can produce a faithful English SOAP note from such consultations, and how evenly it serves different speakers. On 640 AfriSpeech-200 test clips, Whisper-small reaches a word error rate (WER) of 0.434 zero-shot; a LoRA fine-tune on 360 clips from six accents lowers WER on those accents from 0.373 to 0.284 while WER on 36 held-out accents rises from 0.515 to 0.626, though not significantly once speakers are re-drawn, with no overall change we can distinguish from zero. For Twi, Whisper-small cannot transcribe at all (WER 6.62), the MMS-1b-all Akan adapter reaches WER 0.587 on 500 UGSpeechData clips from 82 unseen speakers, and fine-tuning the adapter lowers it to 0.449 [0.417, 0.486]. To measure how recognition errors reach the note, we inject errors at our measured WERs into ten fictional bilingual consultations: fact recall of Gemini-generated notes falls from 0.76 on clean transcripts to 0.63 [0.58, 0.68] at WER 0.43. A grounding check that verifies each sentence against the transcript turns it cites catches planted errors with precision 0.973 and recall 0.766, but cannot judge the 31% of correct sentences that rest on Twi, so the safety net is weakest for Twi-speaking patients.

## Introduction
In a Ghanaian outpatient clinic the consultation ends with a note in English, but the conversation behind it is often not in English: the patient describes the fever in Twi, answers a question with "daabi", or switches language mid-sentence. A system that listens and drafts the note could give the doctor time back, but only if it hears local speech correctly and only if the doctor can trust that every sentence was actually said (§1).

We ask three questions. **RQ1 (accuracy):** how much does fine-tuning reduce recognition errors for accented English and Twi clinical speech? **RQ2 (fairness):** how large are the gaps between accents, between English and Twi, and on accents never seen in training? **RQ3 (safety):** how do recognition errors carry into the note, and how many unsupported sentences can an automatic check catch?

Our contributions, each backed by a file in the repository:
- a fixed 640-clip accented-English test set and a zero-shot versus LoRA comparison, including a negative result on held-out accents (§3.3; evidence/e3-640-compare.txt);
- ten fictional English–Twi consultation scripts with reference notes and 124 gold facts, with Twi and doses checked by a team member (§3.2; data_scripts/consultations/);
- an error injector calibrated to our measured WER and error mix, used to trace recognition errors into generated notes (§3.6; evidence/x3-fact-survival-measured-mix.txt);
- a grounding check that links every note sentence to the turns that support it and flags or withholds judgement, evaluated on 47 notes with planted errors (§3.5; evidence/v4-grounding-planted.md);
- a public web app where a reader can damage a transcript, generate a note and see each sentence checked (page 1; evidence/i4-live-check.md).

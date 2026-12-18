# Abstract and introduction

Owner: Nana · Page budget: 0.5 · Status: draft 1 (2026-12-17), checked by: nobody yet

Every claim cites a source we read or an evidence file. Results stay TBD until they exist.

For page 1 of the PDF (under the title):
- Code: https://github.com/ASU-MICS-2028/nlp-group-2-final-project
- Live web app: https://nlp-group-2-final-project.vercel.app/ (try a consultation, damage the transcript, see the note checked; evidence/i4-live-check.md)

## Abstract
Ghanaian clinic records are written in English, yet patients often speak Twi, accented English, or both. We evaluate whether a speech-to-note pipeline produces faithful English SOAP notes evenly across speakers. On 640 AfriSpeech-200 test clips, zero-shot Whisper-small reaches 0.434 WER; LoRA fine-tuning on 360 clips from six accents lowers WER from 0.373 to 0.284 on 251 Ghana, Yoruba, Igbo, and Hausa clips, while 36 held-out accents rise non-significantly from 0.515 to 0.626, yielding no significant overall gain. For Twi (500 UGSpeechData clips, 82 unseen speakers), Whisper-small fails (WER 6.62), whereas MMS-1b-all with an Akan adapter drops from 0.587 to 0.449 [0.417, 0.486] after fine-tuning. Injecting errors at measured WERs into ten fictional bilingual consultations reduces Gemini note fact recall from 0.76 to 0.63 [0.58, 0.68] at WER 0.43. A turn-level grounding check catches planted errors with 0.973 precision and 0.766 recall, but cannot verify the 31% of true sentences resting on Twi without prior machine translation (recall 0.915).

## Introduction
In Ghanaian outpatient clinics, doctor–patient consultations blend accented English and Twi—patients report symptoms in Twi, answer “daabi” (“no”), or code-switch mid-sentence—while the record is written in English (§1). Automated note drafting only helps if it hears local speech accurately and stays grounded in what was actually said.

We address three questions: **RQ1 (accuracy):** how much does fine-tuning cut English and Twi ASR errors? **RQ2 (fairness):** how large are performance gaps across accents, between English and Twi, and on unseen accents? **RQ3 (safety):** how do ASR errors propagate into clinical notes, and how effectively can automatic grounding catch unsupported claims?

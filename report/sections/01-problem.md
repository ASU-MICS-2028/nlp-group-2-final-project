# 1. Problem identification

Owner: Elise · Page budget: 0.75 · Status: draft 1 (2026-12-17, AI draft from docs/proposal.md §1, updated to what we
actually built; checked by: nobody yet)

Every claim cites a source we read or an evidence file. Results stay TBD until they exist. *(check)* marks a claim
whose source is listed but not yet read in full; fix or drop it before the PDF.

## The problem (technical and societal)

In Ghanaian outpatient clinics the medical record is written in English, but the consultation often is not: patients
speak Twi, accented English, or a mix of both in one sentence. A system that listens to the consultation and drafts
the English note could give the doctor time back, but only if it hears local speech correctly and only if the doctor
can trust that every sentence in the note was actually said. Our question is therefore not "can a machine write a
note?" but **"can it write a faithful one, equally well for every patient?"**

## Why it matters in the African context

AfriSpeech-200 was created because clinical speech recognition is common in high-income countries but missing for
African clinicians, and no public benchmark for accented African clinical speech existed before it (Olatunji et al.,
2023). Later work reports that recognition errors on African-accented medical conversations make LLM summaries
worse (Sanni et al., 2025) *(check)*. For Twi the gap is larger still: the widely used Whisper model has no Twi or
Akan language option at all (evidence/f0-feasibility-checks.md, Check 5), and the largest open Akan speech set we
found was published only in 2025 (Wiafe et al., 2025) *(check)*.

## Why it is technically hard

- **Accents.** Off-the-shelf Whisper-small already shows a gap on our English test pilot: word error rate 0.43 for
  Hausa-accented speakers against 0.23 for Setswana-accented speakers (205 clips, evidence/e2-whisper-small-zeroshot.summary.txt).
  Errors on a drug name or a dose matter far more than errors on small words.
- **Twi is low-resource and mixed.** Few labelled hours exist, and real consultations switch language inside a
  sentence (a Twi sentence with "paracetamol" in the middle).
- **Invention.** Both the speech model and the note-writing LLM can produce fluent text that nobody said. Whisper
  invented phrases in about 1% of transcriptions in one study (Koenecke et al., 2024); in a medical record such a
  sentence is a safety risk, not a typo.

## What is new in our approach

1. One evaluation of accented English **and** Twi speech feeding a single English SOAP note.
2. A **grounding check** that links every note sentence to the consultation turns that support it and flags
   sentences with no support (ADR-8).
3. Fictional bilingual consultation scripts (English doctor, Twi/English patient) with reference notes and gold key
   facts, checked by a Twi speaker (data_scripts/consultations/).
4. Measured fairness (accent and language gaps) and error propagation: how recognition errors, injected at the error
   rates we measured, carry into the note (ADR-9).

To our knowledge no single published system combines these four *(check while writing the literature review; adjust
this claim if we find one)*.

## Sources for this section
- Olatunji et al. (2023), AfriSpeech-200, TACL 11 (verified in Prosit 3).
- Sanni et al. (2025), Afrispeech-Dialog, NAACL *(not yet read)*.
- Wiafe et al. (2025), UGSpeechData, Data in Brief 61 *(not yet read)*.
- Koenecke et al. (2024), Careless Whisper, ACM FAccT (abstract checked 2026-12-15).

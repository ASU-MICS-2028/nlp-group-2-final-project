# 1. Problem identification

Owner: Elise · Page budget: 0.75 · Status: draft 1 (2026-12-17, AI draft from docs/proposal.md §1, updated to what we
actually built; checked by: nobody yet)

Every claim cites a source we read or an evidence file. Results stay TBD until they exist. *(check)* marks a claim
whose source is listed but not yet read in full; fix or drop it before the PDF.

## The problem (technical and societal)

In Ghanaian outpatient clinics the medical record is written in English, but patients often speak Twi, accented
English, or a mix of both in one sentence. Our question is not "can a machine write a note?" but **"can it write a
faithful one, equally well for every patient?"**

## Why it matters in the African context

No public benchmark for accented African clinical speech existed before AfriSpeech-200 (Olatunji et al., 2023). Recognition errors on African-accented medical conversations also affect LLM summaries of them (Sanni et al.,
2025). For Twi the gap is larger: Whisper has no Twi option (evidence/f0-feasibility-checks.md), and the open Akan
speech set we train on (UGSpeechData, 104 h) was released only in 2025 (Wiafe et al., 2025).

## Why it is technically hard

- **Accents.** Off-the-shelf Whisper-small already shows a gap in our English pilot: WER 0.43 for Hausa-accented
  against 0.23 for Setswana-accented speakers (evidence/e2-whisper-small-zeroshot.summary.txt), and a misheard
  drug or dose matters more than a small word. Twi has few labelled hours, and consultations
  switch language inside a sentence.
- **Invention.** The speech model and the note-writing LLM can both produce fluent text nobody said (Koenecke et al.,
  2024); in a medical record that is a safety risk, not a typo.

## Sources for this section
- Olatunji et al. (2023), AfriSpeech-200, TACL 11 (verified in Prosit 3).
- Sanni et al. (2025), Afrispeech-Dialog, NAACL (abstract page read 2026-12-17, see §2).
- Wiafe et al. (2025), UGSpeechData, Data in Brief 61 (paper not accessible; facts from the dataset page, evidence/t1-akan-data-card.md).
- Koenecke et al. (2024), Careless Whisper, ACM FAccT (abstract checked 2026-12-15).

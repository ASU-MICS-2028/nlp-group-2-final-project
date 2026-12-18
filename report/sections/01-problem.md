# 1. Problem identification

Owner: Elise · Page budget: 0.75 · Status: draft 1 (2026-12-17, AI draft from docs/proposal.md §1, updated to what we
actually built; checked by: nobody yet)

Every claim cites a source we read or an evidence file. Results stay TBD until they exist. *(check)* marks a claim
whose source is listed but not yet read in full; fix or drop it before the PDF.

## The problem (technical and societal)

In Ghanaian outpatient clinics, bilingual consultations must be condensed into an English record, often with mid-sentence code-switching. Our core question is not whether a model can write a note, but **whether it writes a faithful one equally well for every patient.** Documentation takes clinicians' time away from patients, which is why ambient AI scribes are now being deployed (Tierney et al., 2024); but a scribe that hears some patients worse writes worse records for them, as speech recognisers already make almost twice as many errors for some speaker groups (Koenecke et al., 2020).

## Why it matters in the African context

No public African-accented clinical speech benchmark existed before AfriSpeech-200 (Olatunji et al., 2023), and ASR errors on African-accented medical talk degrade downstream LLM summaries (Sanni et al., 2025). For Twi, the data gap is sharper: Whisper omits Twi (evidence/f0-feasibility-checks.md), and the open Akan corpus we train on (UGSpeechData, 104 h) appeared only in 2025 (Wiafe et al., 2025).

## Why it is technically hard

- **Accents & low resources.** Zero-shot Whisper-small already diverges across accents on our 640-clip set (Hausa WER 0.43 vs Swahili 0.33 and Ghana 0.34; evidence/v2-fairness.md), where a misheard drug or dose carries high risk. Twi has far fewer labelled hours and frequent code-switching.
- **Invention.** Both ASR models and note-writing LLMs can hallucinate fluent text nobody said (Koenecke et al., 2024)—a clinical safety hazard, not a typo.
- **Compounding errors.** A misheard word in the transcript can become a fluent, wrong sentence in the note (Sanni et al., 2025), and summarisers invent content even from clean input (Maynez et al., 2020).

## Sources for this section
- Olatunji, T., et al. (2023). AfriSpeech-200: Pan-African accented speech dataset for clinical and general domain ASR. *TACL*, 11. https://aclanthology.org/2023.tacl-1.93
- Sanni, M., Abdullahi, T., Kayande, D. D., et al. (2025). Afrispeech-Dialog: A benchmark dataset for spontaneous English conversations in healthcare and beyond. *Proceedings of NAACL 2025*, 8399–8417. https://doi.org/10.18653/v1/2025.naacl-long.426
- Wiafe, I., Abdulai, J.-D., Ekpezu, A. O., et al. (2025). UGSpeechData: Audio datasets for Akan, Ewe, Dagbani, Dagaare and Ikposo. *Data in Brief*, 61, 111880. https://doi.org/10.57760/sciencedb.22298
- Koenecke, A., Choi, A. S. G., Mei, K. X., Schellmann, H., & Sloane, M. (2024). Careless Whisper: Speech-to-text hallucination harms. *Proceedings of ACM FAccT 2024*. https://arxiv.org/abs/2402.08021
- Koenecke, A., et al. (2020). Racial disparities in automated speech recognition. *PNAS*, 117(14). https://pmc.ncbi.nlm.nih.gov/articles/PMC7149386
- Maynez, J., Narayan, S., Bohnet, B., & McDonald, R. (2020). On faithfulness and factuality in abstractive summarization. *Proceedings of ACL 2020*, 1906–1919. https://doi.org/10.18653/v1/2020.acl-main.173
- Tierney, A. A., Gayre, G., Hoberman, B., et al. (2024). Ambient artificial intelligence scribes to alleviate the burden of clinical documentation. *NEJM Catalyst*, 5(3). https://doi.org/10.1056/CAT.23.0404

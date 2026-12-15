# Proposal: bilingual, traceable clinical notes for Ghanaian consultations

Written to match the final project rubric. Each heading below becomes a report section. Status: **draft, 2026-12-15**;
claims marked *(check)* still need someone to open the source and confirm.

## 1. Problem identification (rubric 10%)

**The problem.** Ghanaian clinicians write notes in English, but many consultations happen in Twi, in accented
English, or in a mix of both. Writing notes takes time away from patients. A speech-to-note system could help, but
only if it is accurate for local accents and languages, and only if a doctor can trust that the note says what was
actually said.

**Why it is hard (technical).**
- Speech recognition works worse on African-accented English, and errors on drug names or doses matter far more
  than errors on small words.
- Twi is a low-resource language for speech technology, and real consultations switch between Twi and English inside
  one sentence (for example, a Twi sentence with "paracetamol" in the middle).
- Generative models (both Whisper and LLMs) can **invent** text that was never spoken. In a medical record that is a
  safety risk.

**Why it matters for Africa.** AfriSpeech-200 was built because clinical ASR is common in high-income countries but
missing for overworked African clinicians, and because no public benchmark for accented African clinical ASR existed
before it (Olatunji et al., 2023). AfriSpeech-Dialog later showed that ASR errors on African-accented medical
conversations make LLM summaries worse (Sanni et al., 2025).

**Our contribution (what is new).**
1. A pipeline that handles **both** accented English and Twi speech in one consultation and produces one English note.
2. A **grounding check** that links every note sentence to the audio it came from and flags unsupported sentences.
3. A small, consented, **fictional bilingual consultation test set** (Twi patient, English doctor), with reference
   notes and fact lists.
4. Measurements of fairness (accent and language gaps) and error propagation (ASR errors → note errors).

## 2. Literature review (rubric 15%) — starter map

Each area needs 3–5 sources in the final report. Owners extend these in `knowledge/reading-list.md`.

| Area | Key sources (venue, year) | What we take from it | Owner |
|---|---|---|---|
| African-accented clinical ASR | AfriSpeech-200 (TACL 2023); AfriSpeech-Dialog (NAACL 2025) | Data, benchmark, evidence that ASR errors hurt summaries | Perfect |
| Speech models and fine-tuning | Whisper (Radford et al., ICML 2023); LoRA (Hu et al., ICLR 2022) | Base model and cheap fine-tuning | Perfect |
| Ghanaian-language speech | UGSpeechData (Wiafe et al., Data in Brief 2025) | Akan/Twi training data | Elise |
| Fairness in ASR | Koenecke et al. (PNAS 2020) | Racial/accent error gaps; how to report them | Opei |
| Hallucination harms | Careless Whisper (Koenecke et al., FAccT 2024) | ~1% of Whisper transcripts held invented phrases; harm types | Nana |
| Clinical note generation | ACI-Bench (Yim et al., Scientific Data 2023) | Task framing, note metrics, ASR vs human transcripts | Nana |
| Medical LLMs in Africa | AfriMed-QA (ACL 2025) | LLM medical knowledge gaps in African contexts | Opei |
| LLM correction of ASR (optional) | HyPoradise (NeurIPS 2023) | Using N-best lists to correct ASR errors | Perfect |

Gap we fill: no source above combines accented English **and** Twi speech, clinical notes, and sentence-level
grounding in one evaluated pipeline *(check while reviewing; adjust the claim if we find one)*.

## 3. Solution and evaluation (rubric 50%)

### Research questions
- **RQ1 Accuracy.** How much does fine-tuning reduce errors for English and Twi clinical speech, overall and on
  medical terms?
- **RQ2 Fairness.** How big is the best-to-worst accent gap, the English-to-Twi gap, and the gap on accents never
  seen in training?
- **RQ3 Safety.** How do ASR errors carry into the note, and how many invented sentences does grounding catch?

### Method (details in docs/architecture.md and PLAN.md)
1. English ASR: Whisper-small, zero-shot vs LoRA fine-tuned on AfriSpeech clinical (Phase 1).
2. Twi ASR: zero-shot candidates vs a fine-tuned model on an Akan subset of UGSpeechData (Phase 2).
3. Note generation: an LLM with a fixed SOAP template (Phase 3).
4. Grounding: match each note sentence to the transcript turns that support it, using word timestamps to point back
   to the audio; flag sentences with no support (Phase 3).

### Data
| Set | Source | Used for |
|---|---|---|
| English train / test | AfriSpeech-200 clinical split; held-out accents for the unseen-accent test | RQ1, RQ2 |
| Twi train | Akan subset of UGSpeechData | RQ1 |
| Bilingual consultation test set | Our 20 fictional scripts, recorded by consenting volunteers | RQ1–RQ3 end to end |
| English conversations (optional) | AfriSpeech-Dialog medical conversations | RQ3 extra check |

### Evaluation
| Question | Metric | Compared |
|---|---|---|
| RQ1 | WER, CER, medical-term recall | zero-shot vs fine-tuned, per language |
| RQ2 | Per-accent WER, best–worst gap, held-out accent WER, English vs Twi gap, bootstrap CIs | standard vs accent-balanced training |
| RQ3 | Note fact recall and precision; invented-sentence rate; grounding flag precision/recall (with planted errors) | notes from perfect transcripts vs from ASR transcripts |

Fair comparison rules (kept from Prosit 3): same data, split and metric; record hardware and seeds; report negative
results.

## 4. Ethical analysis (rubric 10%) — starter

- **Fairness:** a tool that works worse for some accents or for Twi speakers gives those patients worse records. We
  measure this directly (RQ2) and report it even if it looks bad.
- **Invented content:** an invented symptom or drug in a record can cause harm (Careless Whisper). The grounding
  check and a mandatory doctor sign-off are our mitigations; we measure how well the check works (RQ3).
- **Privacy and consent:** we use fictional scripts only, consented volunteers, audio kept off GitHub. See
  docs/ethics-and-data.md.
- **Accountability and automation bias:** doctors may trust a fluent note too much. The flags are designed to slow
  them down where it matters.
- **Language inclusion and data sovereignty:** Twi speakers should benefit from the tools built on their language.
  We credit data sources and follow their licences.

## 5. Each member's contribution

Filled in from PLAN.md owners and the journey log at the end of the project (Phase 6, R5).

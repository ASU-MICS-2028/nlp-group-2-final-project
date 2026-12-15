# Decisions (short ADRs)

Accepted ADRs are never edited, only superseded by a new one. Status: proposed | accepted | superseded by ADR-N.
The five below are **proposals for the P0.3 decision spike** (2 hours max). Candidates marked *(check)* must be
confirmed on their official model card or docs before the ADR is accepted.

## Template
### ADR-N: title
- Status:
- Date:
- Chose:
- Why:
- Gave up:
- Options considered (cost, risk):

## P0.3 decision status

ADR-1 to ADR-5 are proposals for the decision spike. ADR-6 and ADR-7 carry over decisions the team agreed in
Prosit 3 (2026-12-01). They stay proposed until the team records acceptance here.

---

### ADR-1: English ASR model and fine-tuning method
- Status: proposed
- Date: 2026-12-15
- Chose (proposal): `openai/whisper-small`, the same model as Prosit 3, fine-tuned with LoRA on the AfriSpeech-200
  clinical train split.
- Why: we already have its zero-shot result (WER 0.3065 on 20 clips), the adapter code and the know-how. LoRA trains
  a small add-on instead of the whole model, so it fits a free Colab T4.
- Gave up: larger Whisper models (better accuracy, too slow for free GPUs).
- Options considered (cost, risk): full fine-tuning (more memory, risk of out-of-memory on T4); whisper-base (faster,
  less accurate).

### ADR-2: Twi ASR model
- Status: proposed
- Date: 2026-12-15
- Chose (proposal): run zero-shot candidates on a small Twi test set, then fine-tune the best one on an Akan subset
  of UGSpeechData.
- Candidates *(check each card for Akan/Twi support and licence)*:
  - Meta MMS (massively multilingual speech): may include Akan *(check)*.
  - Whisper-small fine-tuned on Akan: Whisper's built-in language list may not include Twi *(check)*, so it would
    learn Twi only from our fine-tuning.
  - University of Ghana HCI Lab Akan ASR models (API access on request) *(check)*: a strong local baseline if available.
- Why: comparing candidates first avoids spending our GPU time fine-tuning the wrong model.
- Gave up: training from scratch (Prosit 3 showed our from-scratch RNN reached WER 1.02).

### ADR-3: note generator
- Status: proposed
- Date: 2026-12-15
- Chose (proposal): a small open instruction-tuned LLM that runs on Colab, prompted with a fixed SOAP template and
  2 worked examples. The exact model is picked in the spike from what fits a T4 and has a licence that allows research
  use *(check)*.
- Why: free, reproducible, and every input and output can be logged.
- Gave up: paid API models (better writing, but costs money, and recordings would leave our control).
- Options considered (cost, risk): paid API (cost, privacy); fine-tuning the LLM on notes (no time, no data).

### ADR-4: how grounding works
- Status: proposed
- Date: 2026-12-15
- Chose (proposal): ask the note generator to cite the turn IDs behind each sentence, then **verify** each citation
  independently: a sentence is supported only if its key facts (drug, dose, symptom) appear in the cited turns, checked
  by string/fuzzy matching plus a second LLM yes/no check. Word timestamps from ASR give the audio position.
- Why: self-citation alone can also be invented; the independent check is what makes the flag meaningful.
- Gave up: embedding-similarity only (simpler, but similar-sounding sentences with a wrong dose would pass).

### ADR-5: test data and consent
- Status: proposed
- Date: 2026-12-15
- Chose (proposal): 20 fictional consultation scripts written by the team (doctor in English, patient in Twi or
  mixed), recorded by consenting adult volunteers. Audio kept off GitHub in a shared drive with restricted access;
  only manifests and scripts in the repo.
- Why: real patient recordings are out of scope for a course project; fictional scripts give a known correct note.
- Gave up: realism of spontaneous speech (read speech is cleaner; we say so in the limitations).
- Depends on: P0.4 (lecturer's answer on ethics approval).

---

## Carried over from Prosit 3

### ADR-6: how we compute WER (and CER)
- Status: proposed (carries over Prosit 3 ADR-3, which the team agreed to on 2026-12-01)
- Date: 2026-12-15
- Chose: keep our own WER code (`src/evaluation/wer.py` from Prosit 3) unchanged: word-level edit distance, corpus
  WER = total (S+D+I) / total N, normalisation of Unicode NFC, lower case, non-letter/digit/apostrophe characters to
  spaces, collapse spaces, numbers not converted. **Add CER** with the same normalisation, for Twi and drug names.
- Why: same scoring as Prosit 3, so our new numbers compare directly with the 0.3065 baseline; already tested against
  jiwer on 2,000 random pairs (Prosit 3 evidence/e1-wer-pytest.txt).
- Gave up: Whisper's English number normaliser (same reason as Prosit 3).
- Open: Twi spelling and diacritics need a normalisation rule. Elise proposes one in learnings/twi-asr.md before T2.

### ADR-7: demo tool
- Status: proposed (carries over Prosit 3 ADR-4, which the team agreed to on 2026-12-01)
- Date: 2026-12-15
- Chose: extend the Prosit 3 Gradio demo (local first; Hugging Face Spaces only if time allows).
- Why: already built and tested (audio formats, length limits, input checks); we only add the note view and flags.
- Gave up: a custom web front end (more code for no grade benefit).

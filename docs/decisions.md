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
- Status: superseded by ADR-9 (2026-12-16)
- Date: 2026-12-15
- Chose (proposal): 20 fictional consultation scripts written by the team (doctor in English, patient in Twi or
  mixed), recorded by consenting adult volunteers. Audio kept off GitHub in a shared drive with restricted access;
  only manifests and scripts in the repo.
- Why: real patient recordings are out of scope for a course project; fictional scripts give a known correct note.
- Gave up: realism of spontaneous speech (read speech is cleaner; we say so in the limitations).
- Depends on: P0.4 (lecturer's answer on ethics approval).

---

## Sprint adjustments (proposed 2026-12-15, after the PLAN reset)

ADR-4 and ADR-5 above were written for the 7-week plan. The sprint cut E5 (word timestamps) and T4 (volunteer
recordings), so parts of them no longer fit. ADR-8 and ADR-9 are proposals to replace those parts; if the team accepts
them, mark ADR-4 and ADR-5 "superseded by ADR-8 / ADR-9" in the same PR.

### ADR-8: grounding links to transcript turns, not audio time (sprint)
- Status: proposed
- Date: 2026-12-15
- Chose (proposal): keep ADR-4's method (the generator cites turn IDs; our code verifies each citation by checking the
  sentence's key facts appear in the cited turns, by string/fuzzy match), but `supported_by` holds **turn IDs only**,
  with no start/end times. The second LLM yes/no check is optional, only if time allows.
- Why: E5 (word timestamps) is cut, and the scripts have no audio. A turn ID is enough to show a doctor where a
  sentence came from and to measure the flag (V4).
- Gave up: "click a sentence to hear the audio" (it was in I2, also cut).
- Options considered (cost, risk): embedding similarity only (cheap, but a sentence with the wrong dose can still look
  similar); LLM-only check (easy, but the checker can also be wrong, and costs quota).

### ADR-9: test consultations are text scripts; no recordings, ASR errors are injected (sprint)
- Status: accepted (2026-12-16, option 2; proposed by Opei, chosen by Kobina for the team)
- Date: 2026-12-15, decided 2026-12-16
- Chose: the test consultations are N3's fictional text scripts (format: data_scripts/README.md). Their turns are the
  **perfect transcripts** for N1, N2, V3 and V4. For the **ASR transcripts** in V3 we inject ASR-style errors into
  those turns (`src/evaluation/error_injector.py`, X3) at a range of WERs, and we **anchor the curve with real WERs
  measured on real audio we already have**: English on the AfriSpeech clinical test set (E2/E3), Twi on UGSpeechData
  Akan (T2/T3). The report reads the curve at those measured WERs ("at our measured English WER and Twi WER, this
  share of the facts survives") and says plainly that the consultation errors are simulated.
- Why: no recording, so no consent process, no audio storage and no recording time in a 3-day sprint; the curve covers
  every WER, not just the one our system happens to reach; the real-audio WERs keep it tied to our actual systems.
- Gave up: real code-switched consultation audio (a doctor and a Twi-speaking patient in one recording), so we cannot
  show how ASR errors fall in a real mixed conversation; option 1 (teammates read 2-3 scripts aloud, real errors,
  needs the self-consent note) and option 3 (AfriSpeech clips only: no Twi, no consultation structure). Synthetic
  speech (text-to-speech, e.g. Meta MMS Akan) was also considered for an end-to-end demo and not chosen: it is cleaner
  than real speakers, so its ASR errors would look too small.
- Follow-ups this creates: the injector applies one error rate to every turn; reading the curve at separate English and
  Twi WERs needs a per-language target (English turns at the E2 WER, Twi and mixed turns at the T2 WER). I1 runs from
  transcripts (perfect or injected) to note and flags; the speech step is shown on real AfriSpeech / UGSpeechData clips.
- Since nobody is recorded, P0.4 (recording consent) is closed: see docs/ethics-and-data.md.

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

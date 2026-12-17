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


### ADR-11: project website and web app (supersedes the hosting part of ADR-7)
- Status: proposed (the team agreed on 2026-12-16 to build a website; Kobina chose a live web app with a backend on
  2026-12-16, replacing the earlier GitHub Pages + Hugging Face Space plan; still to agree as a team: whose Vercel
  account and whose Gemini key/quota it runs on)
- Date: 2026-12-16
- Chose (proposal): one web app in `web/`, hosted on Vercel's free Hobby plan (Root Directory `web`):
  - pages: `web/public/` (home, how it works, explore the notes, results, data/ethics/team, try it), plain
    HTML/CSS/JS; every number comes from evidence/ through `src/demo/site_data.py`;
  - backend: `web/app.py` (FastAPI): `/api/inject` (X3 error injector), `/api/check` (N2 grounding check, needs no
    model), `/api/note` (N1 note generator on Gemini, then N2; needs the GEMINI_API_KEY and GEMINI_MODEL host
    secrets, never in the repo); `/api/transcribe` (Kobina asked for recording on 2026-12-16: a short browser
    recording is written out by Gemini with the same key, since our Whisper cannot run on the free host; the page
    says so, warns against recording real patients, and stores nothing);
  - `/api/note` is not an open proxy to the key (review on #18): it writes notes only for one of our scripts, sent
    by id (the server loads it and runs the injector itself), or for a transcript that `/api/transcribe` made on
    this page (an HMAC token proves it). Calls are braked per visitor (Vercel sets the client IP header) and for
    all visitors together (30 per 10 minutes per server instance).
  - the code it runs is copied from src/ into `web/lib/` by `web/sync.py`; a test fails when a copy is stale.
- Why: the marker can try the real pipeline (damage a transcript, write a note, edit a sentence, see it checked),
  and the site is always on and free. Vercel Hobby runs Python/FastAPI functions (checked 2026-12-16 on vercel.com
  docs: Python runtime, FastAPI preset, `public/` served by the CDN, 300 s max duration, 500 MB function bundle).
  Free Hugging Face CPU Spaces for Gradio/Docker need PRO since July 2026, and GitHub Pages needs an org admin to
  switch on, so both were dropped. A separate `web/` root keeps the repo's ASR stack (librosa, numpy) out of the
  function. If the model is off, out of quota or fails, the page says so and uses our hand-written notes, and the
  Explore page needs no backend at all.
- Gave up: (B) static site only (nothing to try); (C) Gradio on a Hugging Face ZeroGPU Space (small daily quota,
  account older than 30 days); (D) live speech recognition (an ASR model does not fit the free function; the app
  starts from the transcript and simulates recognition errors with X3 instead).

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

---

### ADR-10: E3 puts LoRA in the decoder only and trains on the Mac
- Status: proposed (adjusts ADR-1, which is still proposed)
- Date: 2026-12-16
- Chose: LoRA on q_proj and v_proj of the **decoder** only, encoder frozen, on a 360-clip subset, on an Apple M4 (MPS).
- Why: with LoRA in the encoder too, a smoke test took about 165 s per step on this machine; decoder-only took about
  2 s per step in a 3-step test (the full run was slower, because the machine swapped).
- Gave up: adapting the encoder, which is the part that hears the accent. Results may understate what LoRA can do.
- Options considered (cost, risk): Colab T4 with encoder+decoder LoRA (ADR-1's plan; not tried); fewer clips.

### ADR-12: note model for N1 is Gemini, `gemini-4-hydrogen` with `gemini-3.8-flash` as fallback (replaces ADR-3's proposal)
- Status: proposed (Nana, 2026-12-17; team to accept). If accepted, mark ADR-3 "superseded by ADR-12".
- Date: 2026-12-17
- Chose (proposal): the Gemini API free tier through the existing `gemini` backend in `src/notes/generate.py`.
  Primary `gemini-4-hydrogen`; fallback `gemini-3.8-flash`. Temperature 0, JSON answer, prompt saved with each note.
- Rules:
  1. **One model for every run** (X3 curve, V3, V4). The fallback is chosen *before* the main run, after the quick
     test, and then used for everything. The two are never mixed in one comparison.
  2. Quick test first: N1 on c01 and c04 (both have Twi turns) with each model. Check for valid JSON, digits ("4
     tablets"), and Twi turns read sensibly. Hydrogen is used unless it fails one of these.
  3. Before the run, record here the exact model id used and the free-tier limits (requests per minute and per day)
     read in Google AI Studio, with the date. TBD: limits, quick-test result, final model id.
  4. Runs and the website use **separate Google projects/keys**: limits are per project, so website visitors would
     otherwise use up the run quota (ADR-11).
  5. The key lives only in `.env`, Colab secrets or host secrets. Never in the repo, a PR or a chat.
- Why: ADR-3 proposed an open model on Colab, but the N1 code, tests and the web app (ADR-11) are built around the
  Gemini backend, and no open model was ever picked or tested. On Google's official pages (read 2026-12-17, via
  ai.google.dev, which redirects to aistudio.google.com/docs/...):
  - Models page: `gemini-4-hydrogen` is listed under Gemini 4, and Google recommends it (or 3.5 Flash-Lite) for new
    projects. No stable/preview label is shown for it. `gemini-3.8-flash` is listed as **stable**.
  - Pricing page: both are free of charge on the free tier.
  - Rate-limits page: free-tier requests per minute and per day are not published for text models; they are shown
    only in AI Studio. Limits apply per project, not per key; the daily count resets at midnight Pacific time.
  - Expected volume: 10 scripts x 6 WER levels x 3 seeds = 180 notes, plus 10 from perfect transcripts, about 200
    calls. If the daily limit is lower, the run is spread over two days on the same model, or uses fewer seeds.
- Gave up:
  - an open model on Colab (no quota, but not tested, and a free T4 session can disconnect mid-run);
  - paid models such as `gemini-4-carbon` / `gemini-4-neon` (listed as not available on the free tier);
  - `gemini-2.5-flash`, which is deprecated: the models page says requests to it are automatically routed to
    another model (`gemini-3.5-flash-lite`), so a "pinned" id would not stay pinned.
- Costs and risks:
  - The free tier's content is "used to improve our products" (pricing page). This is acceptable only because every
    script is fictional; real consultations could not use this route. The ethics section (R4) says so.
  - Hydrogen has no stable label, so its behaviour could change. The quick test and the saved prompt and model id
    per note limit the damage; the fallback is the stable 3.8 Flash.
  - JSON mode, temperature and Twi handling are not stated on these pages. The quick test checks them.

### ADR-13: the web app folder is `app/`, backend `app/main.py` (changes the folder part of ADR-11)
- Status: proposed (Nana, 2026-12-17)
- Date: 2026-12-17
- Chose: rename `web/` to `app/` and `web/app.py` to `app/main.py`; Vercel Root Directory `app`; no `vercel.json`
  (its `functions` block for `app.py` failed the build with `[unused_function]`, removed in 7a0037d). Everything
  else in ADR-11 stays: pages in `app/public/`, copies of our code in `app/lib/` made by `app/sync.py`.
- Why: Nana chose this while getting the first Vercel deploy to work. Vercel's FastAPI docs list `main.py` and an
  `app/` folder among the default entrypoint places (vercel.com/docs/frameworks/backend/fastapi, read 2026-12-17).
  Keeping the Root Directory at `app` (not the repo root) keeps ADR-11's point: Vercel installs only
  `app/requirements.txt` (FastAPI), not the repo's ASR stack.
- Gave up: keeping `web/` with Root Directory `web` (also works; tested locally in a clean copy on 2026-12-17).
- Costs/risks: older notes, evidence and journey entries still say `web/`; they are history and were not rewritten.
  If Vercel's Root Directory is left at the repo root, it installs librosa and numpy too (slower, bigger bundle).

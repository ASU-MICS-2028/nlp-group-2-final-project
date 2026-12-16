# F0 feasibility checks (2026-12-15)

Method: web search summaries only. We have NOT opened the papers or dataset pages, and have NOT run any code.
Treat every line as "reported, check it" until someone opens the source and writes their name here.

## Check 1: is Twi/Akan training speech usable?
- Source: Wiafe et al., Data in Brief 61 (2025) 111880, "UGSpeechData" (found by search 2026-12-15; paper not read).
- Reported: about 1000 h of validated audio per language, of which about 100 h transcribed (Akan, Ewe, Dagbani, Dagaare, Ikposo).
- NOT found: the dataset's own licence (the CC BY 4.0 notice we saw belongs to the paper, not the data).
- A separate set, UGAkan-ImpairedSpeechData (about 50 h), is a different dataset. Do not mix them up.
- Open: licence (Prosit 3 taught us to read it first), how to download, which Akan variety (Asante Twi vs Fante).
- Status: UNVERIFIED. Blocks T1 (and so T2, T3).

### Check 1 update (2026-12-15, Elise with AI; sources opened, not just search summaries)
- **DOI record** (DataCite API, `https://api.datacite.org/dois/10.57760/sciencedb.22298`, read 2026-12-15):
  licence **Creative Commons Attribution 4.0 International (cc-by-4.0)**; publisher Science Data Bank; version V7,
  issued 2025-03-26, updated 2026-02-20; **163,223,691,388 bytes (about 163 GB) in 16 files**.
  Description says: 970,148 audio files (5384.28 h), 93,262 transcribed (518 h), five languages, one subfolder each,
  clips 15 to 30 s, speakers describing 1000 culturally relevant images.
- **Project page** (`https://hci-lab-ugspeechdata.github.io/speech_data_ghana_ug/`, read 2026-12-15) says
  "This project is licensed under ... (CC BY-NC-ND 4.0)". Its data link is the same DOI. Akan locale code: `ak_gh`.
- **Conflict:** DOI record says CC BY 4.0, project page says CC BY-NC-ND 4.0. We follow the **stricter** one
  (attribution, non-commercial, no redistribution of modified data). A course project is non-commercial and we never
  redistribute audio, so either way our use looks allowed; publishing a fine-tuned model is the grey area
  ("NoDerivatives"), so we note it in the report. Our reading, not legal advice.
- **Not confirmed yet:** whether Akan is one downloadable file or mixed in a 163 GB bundle; whether download needs a
  login; Akan size; which Akan variety (Asante, Akuapem, Fante); audio format and sample rate. The Science Data Bank page
  is drawn by JavaScript and our fetch got only its title, so a person must open it in a browser.
- Hugging Face copy `adwumatech-ai/UGSpeechData` (found by search): API returned 401 without login on 2026-12-15
  (gated or private). Not used.
- Status: **licence found (conflicting, stricter one applied); download feasibility still OPEN.**

### Check 1 update 2 (2026-12-15, Elise opened the Science Data Bank page in a browser; screenshots read by AI)
- Page shows: data volume **152.01 GB**, **16 files**, version 7 (updated 2026-02-26), funding Google LLC.
  152.01 GB matches the DataCite byte count (163,223,691,388 bytes / 1024^3 = 152.01), so both describe the same files.
- Top-level folders: **`Data`** and **`Transcribed data`** (separate). We only need `Transcribed data` (Akan part).
- Fig. 1 on the page, **Akan transcribed**: 18,787 files, **104.38 h** (male 10,920 files / 60.67 h; female
  7,867 files / 43.71 h). Recording places: indoor 9,622, outdoor 8,333, other 501, office 329, car 2.
  Gender is unbalanced (about 58% male by hours), and most audio is not studio-quality: note both in the report.
- Still not seen: size of the Akan file inside `Transcribed data`, whether download needs a login, Akan variety
  (Asante / Akuapem / Fante), audio format and sample rate.

### Check 1 update 3 (2026-12-15, Elise expanded `Transcribed data`; screenshot read by AI)
- `Transcribed data` holds one zip per language plus the images:
  | File | Size | MD5 (as shown on the page) |
  |---|---|---|
  | **Akan.zip** | **7.13 GB** | a5eb315db0cbc5a92995956c08d61c71 |
  | Dagaare.zip | 5.41 GB | 29ca277779fa1b9d4b2972197a74719a |
  | Dagbani.zip | 5.19 GB | 9827a2e15d1aab81c6335b948a900480 |
  | Ewe.zip | 5.28 GB | 7cefd029bbec8a8c64f51b406a7f8dc1 |
  | Ikposo.zip | 5.44 GB | dd73e2736a4aa651e94fd1c0eb1fccb6 |
  | images.zip | 178.94 MB | 83b012f84d51478113efdb997a2d4073 |
- We need only **Akan.zip (7.13 GB)**. Zip plus unzipped copy is roughly 15 GB, which should fit a free Colab disk
  (inference, not measured). After download, check the MD5 above before using the file.
- Each file has its own download button. **No login needed** (Elise tried the download in a browser, 2026-12-15).
- **Update 2026-12-16: GO.** Akan.zip downloaded, MD5 matches; contents in evidence/t1-akan-data-card.md.
- Previous status: **likely GO for Twi** (licence recorded, Akan downloadable as one 7.13 GB file). Final GO once the download
  works and the MD5 matches. Variety, format and sample rate: read from the first files.

## Check 2: does LoRA fine-tuning of Whisper fit a free Colab T4 (16 GB)?
- Source: Hugging Face PEFT guide "int8 training for automatic speech recognition" (official docs).
- Reported there: LoRA on whisper-large-v2 in under 8 GB on a T4; full fine-tuning runs out of memory.
- Whisper-small is much smaller, so it should fit. That is an inference, not a measurement.
- Open: run a 1-step smoke test on Colab and save the log here. Blocks E3 (and T3).
- Status: LIKELY, UNTESTED.

## Check 3: which free LLM writes the notes?
- Source: Google AI for Developers, Gemini API "rate limits" page.
- Official page says limits are per project, per model, reset at midnight Pacific; the exact free numbers are shown in AI Studio.
- Community posts (not official) mention about 250 requests/day for a Flash model and about 100/day for a Pro model.
- Our need: about 20 scenarios x 2 ASR variants x a few prompt versions, so a few hundred calls at most.
- Fallback: a small open-weights instruct model on Colab, no quota.
- Open: read the numbers in AI Studio and pick one (ADR-3). Blocks N1.
- Status: UNDECIDED.

## Check 4: lecturer approval
- The team reports the lecturer said approval is no longer needed (relayed by Perfect, 2026-12-15, not in writing).

## Check 5: which Twi/Akan ASR models can T2 test? (ADR-2 candidates)
Method: Hugging Face model API and config files, read 2026-12-15 by Elise with AI. No model was run.
- **openai/whisper-small:** `generation_config.json` lists 99 languages, with **no Akan or Twi token**
  (`<|ak|>`, `<|tw|>` absent; Hausa, Yoruba, Swahili, Lingala present). So zero-shot Whisper can't be told to
  transcribe Twi, and it will learn Twi only from our fine-tuning. A zero-shot run is only a "floor" number.
- **facebook/mms-1b-all:** licence **cc-by-nc-4.0**, not gated. The repo has an **Akan adapter**
  (`adapter.aka.safetensors`, ISO 639-3 code `aka`), so it can do zero-shot Akan out of the box. No separate
  `twi` adapter found.
- **facebook/mms-300m:** pretrained only, no Akan adapter. Not a zero-shot candidate.
- **Community Akan models** (HF search "akan"/"twi", ASR, sorted by downloads), e.g.:
  - `asr-africa/wav2vec2-xls-r-akan-50-hours`: apache-2.0, base wav2vec2-xls-r-300m, **training data not stated**.
  - `GiftMark/akan-whisper-model`: no licence tag, trained on `Lagyamfi/akan_audio_processed`.
  - Risk: if one was trained on UGSpeechData, testing it on UGSpeechData would be unfair (it has seen the test
    data). Use one only if its card names its training data, and say so in the report.
- **UG HCI Lab Akan models** (named in ADR-2): not found on Hugging Face by this search. Not checked further.
- Status: **candidates confirmed for T2:** MMS-1b-all + `aka` adapter (real zero-shot baseline), Whisper-small
  (floor; also the fine-tune base shared with E3). Community model: optional, only with known training data.

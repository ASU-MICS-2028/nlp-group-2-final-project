# Architecture

How the parts fit together, who owns each part, and what each part hands to the next. GitHub renders the diagram.

```mermaid
flowchart TD
    A[Consultation audio<br/>+ turn list: speaker, language, start, end] --> B{Language of turn}
    B -- English --> C[English ASR<br/>Whisper-small + LoRA<br/>owner: Perfect]
    B -- Twi / mixed --> D[Twi ASR<br/>fine-tuned on Akan data<br/>owner: Elise]
    C --> E[Transcript<br/>turns + word timestamps]
    D --> E
    E --> F[Note generator<br/>LLM + SOAP template<br/>owner: Nana]
    F --> G[Grounding check<br/>each sentence → supporting turns<br/>owner: Nana]
    E --> G
    G --> H[English SOAP note<br/>unsupported sentences flagged<br/>click a sentence to hear the audio]
    H --> I[Doctor reviews and signs off]
    E -. scored by .-> V[Evaluation<br/>owner: Opei]
    H -. scored by .-> V
```

## Interfaces (what each step passes on)

Keeping these formats fixed lets every owner work in parallel with fake inputs until the real ones exist.

**1. Turn list (input), CSV:** `consultation_id, turn_id, speaker (doctor|patient), language (en|tw|mixed), start_s, end_s, audio_path`

**2. Transcript (ASR output), JSON per consultation:**
```json
{"consultation_id": "c01",
 "turns": [{"turn_id": 3, "speaker": "patient", "language": "tw",
            "text": "...", "words": [{"w": "paracetamol", "start": 12.4, "end": 13.1}],
            "model": "asr_twi@v1"}]}
```

**3. Note (note generator output), JSON:**
```json
{"consultation_id": "c01",
 "sections": {"subjective": [...], "objective": [...], "assessment": [...], "plan": [...]},
 "sentences": [{"id": "s1", "section": "plan", "text": "Paracetamol 1 g three times daily.",
                "supported_by": [{"turn_id": 7, "start": 40.2, "end": 44.0}], "flag": false}]}
```

**4. Reference files (for evaluation), per fictional script:** the script, a reference SOAP note, and a key-facts list
(`fact_id, type (symptom|drug|dose|diagnosis|plan), value`).

**Sprint version (2026-12-15, see ADR-8 (proposed) and ADR-9 (accepted 2026-12-16) in docs/decisions.md):**
- One JSON file per script holds all three parts of interface 4 (turns, reference note, key facts). Full field list:
  data_scripts/README.md; example: data_scripts/consultations/c01.json.
- No consultation audio at all (ADR-9): nobody is recorded; the "ASR transcript" of a script is the script with
  injected errors (X3), read at the WERs measured on real AfriSpeech (English) and UGSpeechData (Twi) audio.
- No timestamps: `start_s`, `end_s`, `audio_path` and `words` are left out, and `supported_by` is a
  list of turn IDs (e.g. `[4]`), not objects with start/end times.
- Fact types gain `history` (e.g. drug allergies, medicine taken at home) and `finding` (e.g. temperature, test
  result), because these did not fit the five types above.

## Design choices that keep the project doable

- **Turns are given, not detected.** Each consultation comes with a turn list (who spoke, in which language, when),
  because the scripts are ours. Automatic speaker and language detection is a Could task (I3), not a requirement.
- **Fictional scripts only.** No real patients, so no real patient data to protect, and every script has a known
  correct answer.
- **Free tiers.** Google Colab T4 for training; models published on Hugging Face; no paid APIs unless the team agrees
  in an ADR.
- **Reuse Prosit 3.** WER code, manifest builder, Whisper adapter and Gradio demo come over with a link back.

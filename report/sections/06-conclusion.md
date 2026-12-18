# Conclusion and limits

Owner: Nana · Page budget: 0.25 · Status: draft 1 (2026-12-17), checked by: nobody yet

Every claim cites a source we read or an evidence file. Results stay TBD until they exist.

Adapting Whisper-small on six accents improved Ghanaian-speaker accuracy without a significant overall English gain or a narrower accent gap (§3.3, §3.6); a token cap on decoding brings LoRA's overall WER below zero-shot's, but not significantly, and held-out accents stay worse, while fine-tuning MMS's Akan adapter cut Twi WER substantially yet still left nearly half of words wrong (0.449, §3.4). Downstream, ASR errors strip roughly one-sixth of facts from generated SOAP notes (§3.6), and rule-based grounding—effective on English turns—remains blind to Twi without machine translation and cannot catch transcript-level mistakes (§3.5). Safeguards are therefore weakest for highest-risk patients: Twi speakers and critical drug or dose turns. These results rest on fictional scripts, simulated errors and single runs (§3.7), so we position the pipeline as a drafting aid that a doctor reviews and signs, not an unsupervised tool. Clinical use would need consented Twi–English recordings, more Twi training data, a stronger guard against runaway output and a clinician evaluation.

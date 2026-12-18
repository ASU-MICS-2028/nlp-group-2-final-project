# Conclusion and limits

Owner: Nana · Page budget: 0.25 · Status: draft 1 (2026-12-17), checked by: nobody yet

Every claim cites a source we read or an evidence file. Results stay TBD until they exist.

Adapting Whisper-small on six accents improved Ghanaian-speaker accuracy without yielding an overall English gain or narrowing accent gaps (§3.3, §3.6), while fine-tuning MMS's Akan adapter cut Twi WER substantially yet still left nearly half of words wrong (0.449, §3.4). Downstream, ASR errors strip roughly one-sixth of facts from generated SOAP notes (§3.6), and rule-based grounding—effective on English turns—remains blind to Twi without machine translation and cannot catch transcript-level mistakes (§3.5). Safeguards are therefore weakest for highest-risk patients: Twi speakers and critical drug or dose turns. Because these findings rest on fictional scripts, English-calibrated error injection, and single runs (§3.7), the prototype is not clinically ready. Next steps: loop-resistant decoding, native Twi verification, consented bilingual recordings, and clinician audits.

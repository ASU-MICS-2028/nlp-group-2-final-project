# Conclusion and limits

Owner: Nana · Page budget: 0.25 · Status: draft 1 (2026-12-17), checked by: nobody yet

Every claim cites a source we read or an evidence file. Results stay TBD until they exist.

We asked whether a speech-to-note pipeline can write a faithful English note from Ghanaian consultations, equally well for every patient. First, fine-tuning Whisper-small on a few accents helped those accents (WER 0.373 to 0.284) while WER on accents it had not seen rose from 0.515 to 0.626, but not significantly once speakers are re-drawn, so a small accent-targeted fine-tune did not make recognition fairer (§3.3). For Twi, only a model built for it works at all: fine-tuning the MMS Akan adapter lowered WER from 0.587 to 0.449 (CER 0.205 to 0.151), yet more than four in ten words are still wrong (§3.4). Second, recognition errors reach the note: fact recall falls from 0.76 on clean transcripts to 0.63 at the WER we measured (§3.6). Third, a transcript-based grounding check catches most planted errors (precision 0.973, recall 0.766) but cannot read Twi, cannot catch errors already in the transcript, and on real notes flags mainly correct sentences whose drug names or numbers were misheard (§3.5). The safety net is therefore weakest where the need is greatest: Twi-speaking patients and misheard drugs or doses.

These results rest on fictional scripts, simulated recognition errors and single runs (§3.7); the system is not ready for clinical use. Next steps: a way to verify Twi evidence (a Twi-capable checker or a reviewed translation step), a decoding guard against repetition loops, consented role-played recordings to replace injected errors, and a human review of generated notes to measure unsupported content.

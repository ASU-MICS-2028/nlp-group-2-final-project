# Conclusion and limits

Owner: Nana · Page budget: 0.25 · Status: draft 1 (2026-12-17), checked by: nobody yet

Every claim cites a source we read or an evidence file. Results stay TBD until they exist.

Fine-tuning on a few accents helped those accents but did not make English recognition fairer (§3.3); for Twi only a model built for it works, and fine-tuning its adapter still leaves WER at 0.449 (§3.4). Recognition errors reach the note (§3.6), and a transcript-based grounding check catches most planted errors but needs Twi machine-translated and cannot catch errors already in the transcript (§3.5). The safety net is therefore weakest where the need is greatest: Twi-speaking patients and misheard drugs or doses. These results rest on fictional scripts, simulated errors and single runs (§3.7); the system is not ready for clinical use. Next: verify Twi evidence, guard against loops, record consented role-plays, and have clinicians review notes.

# 5. Each team member's contribution

Owner: all · Page budget: 0.25 · Status: skeleton

Every claim cites a source we read or an evidence file. Results stay TBD until they exist.

- Perfect (English ASR): built the 360-clip fine-tuning set and the decoder-only LoRA training script (src/asr_english/finetune_lora.py), ran the zero-shot baseline (E2) and the fine-tune (E3) on the 640-clip test set, and wrote up the result including the negative held-out finding (evidence/e3-640-*). Also reviewed and merged the team's open pull requests on 17 Dec, re-running tests and checking the numbers in X3 and N1 (details in docs/journey.md).
- Elise: TBD
- Nana (Notes and grounding; report integrator): wrote the consultation-script format, the first script (c01) and the script checker (src/notes/scripts.py); proposed the note model (ADR-12); deployed the web app and checked it live (evidence/i4-live-check.md); reviewed the team's evaluation, injector, grounding and web-app pull requests by re-running their numbers, which caught the decimal split in the injector, the empty-citation artefact in the planted set and the open note endpoint; reviewed the V3 hand check; wrote §3.5, the abstract, introduction, §3.1–3.2 and the conclusion. The note generator and grounding check were built with Opei's help (PLAN N1, N2).
- Opei (Evaluation and ethics): wrote the evaluation code (WER/CER, medical-term and drug recall, note fact recall, bootstrap intervals and paired tests, src/evaluation/), the medical term list, the error injector and the speaker-level fairness table (V2), and ran the error-propagation study on 220 generated notes (V3) and the grounding-check evaluation on planted errors (V4); built the grounding check (N2) and note generator (N1) with Nana, and the first version of the web app; wrote §3.6, §4 and parts of §3.7. Covering Elise, ran the Twi T2/T3 experiments on Colab (zero-shot MMS-1b-all and Whisper-small, then fine-tuning the MMS Akan adapter, evidence/t2-t3-twi-asr.txt) and drafted §3.4 from them. Used Claude (AI) for code, runs and first drafts, and for the 20-sentence hand check, which Nana reviewed (docs/ai-tools-usage.md).

(Built from PLAN.md owners and docs/journey.md entries.)

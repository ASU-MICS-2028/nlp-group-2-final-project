# 5. Each team member's contribution

Owner: all · Page budget: 0.25 · Status: skeleton

Every claim cites a source we read or an evidence file. Results stay TBD until they exist.

- Perfect (English ASR): built the LoRA fine-tune and ran the English evaluations (E2, E3), wrote §3.3 and §3.7, and reviewed and merged most pull requests.
- Elise (Twi data; repo check): set up the repository; recorded the UGSpeechData licence; downloaded and checked the Akan data, wrote the extractor that recovers the damaged archive and the speaker-disjoint Twi split (T1), and the MMS Akan adapter that T2 and T3 use (Perfect and Opei ran T2 and T3 while covering her); wrote §1, the Ghanaian-speech literature and the repository check (R8). Used Claude (AI) for code and drafts (docs/ai-tools-usage.md).
- Nana (Notes and grounding; integrator): wrote the script format, c01 and the script checker; proposed the note model (ADR-12); deployed the web app; re-ran teammates' numbers in reviews; wrote §3.1, §3.2, §3.5, the abstract, introduction, conclusion and the clinical-notes literature.
- Opei (Evaluation and ethics): wrote the evaluation code and error injector; ran the fairness, error-propagation and grounding evaluations (V2–V4) and, covering Elise, the Twi experiments (T2, T3); built the note generator and grounding check with Nana; wrote §3.4, §3.6 and §4. Used Claude (AI) for code, runs and drafts (docs/ai-tools-usage.md).

(Built from PLAN.md owners and docs/journey.md entries.)

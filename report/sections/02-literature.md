# 2. Literature review

Owner: all, joined by Elise · Page budget: 1.25 · Status: skeleton

Every claim cites a source we read or an evidence file. Results stay TBD until they exist.

## African-accented clinical ASR (Perfect)
<!-- draft 1, 2026-12-18, written by Opei from sources already cited in this report; checked by: nobody yet -->
AfriSpeech-200 (Olatunji et al., 2023) provides 200 h of read African-accented English across 120 accents and 2,463 speakers (dataset card, read 2026-12-18). Across 13 African languages, Nahabwe et al. (2025) find MMS most data-efficient in very low-resource regimes and Whisper strongest with more data. Whisper is weakly supervised on 680,000 h of web audio (Radford et al., 2023); LoRA (Hu et al., 2022) adapts it via low-rank matrices, letting us test cross-accent generalisation.

## Ghanaian-language speech technology (Elise)
<!-- draft 1, 2026-12-17, AI draft; checked by: nobody yet -->
Meta's MMS covers 1,107 languages, mostly religious readings, “more than halves the word error rate of Whisper on 54 languages” of FLEURS (Pratap et al., 2023), and ships a zero-shot Akan adapter. UGSpeechData (Wiafe et al., 2025; dataset page, paper inaccessible) provides 18,787 Akan image descriptions (104.38 h, 694 speakers; evidence/t1-akan-data-card.md). Neither is clinical speech, and MMS plateaus early on conversational Akan (Nahabwe et al., 2025).

## Clinical note generation and hallucination (Nana)
*Draft 1 (2026-12-17), checked by: nobody yet.*

Physicians rated adapted LLM clinical summaries equivalent (45%) or superior (36%) to experts' (Van Veen et al., 2024), yet hallucination persists across abstractive summarisers (Maynez et al., 2020; Van Veen et al., 2024). ACI-Bench (Yim et al., 2023) benchmarks note generation from doctor–patient dialogue, and detectors such as SelfCheckGPT flag claims that repeated samples disagree on, without any source (Manakul et al., 2023); our check is source-based instead, with rules a doctor can follow. Because LLM citations are often incomplete (Gao et al., 2023), we independently verify each cited turn with transparent rules. Most note evaluations assume clean transcripts, whereas Sanni et al. (2025) show >10% ASR drops on African-accented dialogue that degrade downstream LLM medical summaries.

### Sources for this subsection (abstract pages opened 2026-12-17 unless marked)
- Gao, T., Yen, H., Yu, J., & Chen, D. (2023). Enabling large language models to generate text with citations. *Proceedings of EMNLP 2023*, 6465–6488. https://doi.org/10.18653/v1/2023.emnlp-main.398
- Manakul, P., Liusie, A., & Gales, M. (2023). SelfCheckGPT: Zero-resource black-box hallucination detection for generative large language models. *Proceedings of EMNLP 2023*, 9004–9017. https://doi.org/10.18653/v1/2023.emnlp-main.557
- Maynez, J., Narayan, S., Bohnet, B., & McDonald, R. (2020). On faithfulness and factuality in abstractive summarization. *Proceedings of ACL 2020*, 1906–1919. https://doi.org/10.18653/v1/2020.acl-main.173
- Sanni, M., Abdullahi, T., Kayande, D. D., et al. (2025). Afrispeech-Dialog: A benchmark dataset for spontaneous English conversations in healthcare and beyond. *Proceedings of NAACL 2025*, 8399–8417. https://doi.org/10.18653/v1/2025.naacl-long.426
- Van Veen, D., Van Uden, C., Blankemeier, L., et al. (2024). Adapted large language models can outperform medical experts in clinical text summarization. *Nature Medicine*, 30, 1134–1142. https://doi.org/10.1038/s41591-024-02855-5
- Yim, W., Fu, Y., Ben Abacha, A., Snider, N., Lin, T., & Yetisgen, M. (2023). ACI-Bench: A novel ambient clinical intelligence dataset for benchmarking automatic visit note generation. *Scientific Data*, 10. https://arxiv.org/abs/2306.02022

## Fairness in speech technology (Opei)
<!-- draft 1, 2026-12-18; sources opened 2026-12-15 (see §4 sources) -->
ASR errors are unevenly distributed: five commercial systems averaged WER 0.35 for Black American speakers vs 0.19 for white speakers (Koenecke et al., 2020), and Whisper hallucinates more often for speakers with aphasia (Koenecke et al., 2024). We adapt Koehn's (2004) bootstrap to resample speakers so gaps are claimed only when intervals exclude zero.

### Sources for the ASR, Ghanaian-language and fairness subsections (abstract pages opened 2026-12-18 unless marked)
- Hu, E. J., et al. (2022). LoRA: Low-rank adaptation of large language models. *ICLR 2022*. https://arxiv.org/abs/2106.09685 (reading list)
- Koehn, P. (2004). Statistical significance tests for machine translation evaluation. *EMNLP 2004*. (reading list)
- Koenecke, A., et al. (2020). Racial disparities in automated speech recognition. *PNAS*, 117(14). (§4)
- Koenecke, A., et al. (2024). Careless Whisper: Speech-to-text hallucination harms. *Proceedings of ACM FAccT 2024*. https://arxiv.org/abs/2402.08021 (§4)
- Ministry of Health, Republic of Ghana. (2017). *Standard Treatment Guidelines* (7th ed.).
- Nahabwe, A., Kagumire, S., Musinguzi, D., et al. (2025). Benchmarking automatic speech recognition models for African languages. arXiv:2512.10968. https://arxiv.org/abs/2512.10968
- Olatunji, T., et al. (2023). AfriSpeech-200. *TACL*, 11. (dataset card read 2026-12-18)
- Pratap, V., et al. (2023). Scaling speech technology to 1,000+ languages. arXiv:2305.13516. https://arxiv.org/abs/2305.13516
- Radford, A., et al. (2023). Robust speech recognition via large-scale weak supervision. *ICML 2023*. (reading list)

## The gap we fill
No prior study combines accented English and Twi ASR, measured error propagation into clinical notes, and turn-level grounding evaluated separately for Twi with speaker-level fairness intervals.

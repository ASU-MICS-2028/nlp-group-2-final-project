# 2. Literature review

Owner: all, joined by Elise · Page budget: 1.25 · Status: skeleton

Every claim cites a source we read or an evidence file. Results stay TBD until they exist.

## African-accented clinical ASR (Perfect)
<!-- draft 1, 2026-12-18, written by Opei from sources already cited in this report; checked by: nobody yet -->
AfriSpeech-200 (Olatunji et al., 2023) provides 200 hours of read African-accented English, clinical and general, from
120 accents and 2,463 speakers (dataset card, read 2026-12-18). On 13 African languages, MMS is the most data-efficient model when data is scarce while Whisper is strongest with more data (Nahabwe et al., 2025). We fine-tune Whisper (Radford et al., 2023) with LoRA (Hu et al., 2022), which trains small added matrices, to ask whether a few accents' data generalises.

## Ghanaian-language speech technology (Elise)
<!-- draft 1, 2026-12-17, AI draft; checked by: nobody yet -->
Ghanaian-language technology has been held back by missing data rather than methods (Azunre et al., 2021). Meta's MMS covers 1,107 languages, mostly from religious readings, and "more than halves the word error rate of Whisper on 54
languages" of FLEURS (Pratap et al., 2023); its Akan adapter transcribes Twi with no further training. UGSpeechData (Wiafe et al., 2025; facts from the dataset page, the paper was not accessible) has 18,787 transcribed Akan clips (104.38 h, 694 speakers; evidence/t1-akan-data-card.md). Neither resource is clinical talk. We use MMS as the zero-shot Twi baseline and UGSpeechData for training and testing.

## Clinical note generation and hallucination (Nana)
*Draft 1 (2026-12-17), checked by: nobody yet.*

Generating a SOAP note from a doctor–patient conversation is an established task (Krishna et al., 2021; Yim et al., 2023; Ben Abacha et al., 2023). Adapted language models now match or beat experts at clinical summaries (Van Veen et al., 2024), and AI scribes are in wide use (Tierney et al., 2024).

The central risk is unfaithful content: annotators found "substantial amounts of hallucinated content" in every abstractive summariser studied by Maynez et al. (2020), and in a clinical note one invented dose or reversed negation can cause harm. Detectors use a consistency classifier (Kryściński et al., 2020) or check atomic facts against a trusted source (Min et al., 2023), as our evaluator does with gold facts. Our grounding check is source-based but uses transparent rules a doctor can follow, and it verifies the model's turn citations, since model-written citations are often incomplete (Gao et al., 2023).

Most of this work assumes clean input. Sanni et al. (2025) report a drop of more than 10% when ASR meets African-accented conversations, and that ASR errors affect downstream LLM medical summaries. Negation, long difficult in clinical text (Chapman et al., 2001), is harder still when spoken in Twi.

### Sources for this subsection (abstract pages opened 2026-12-17 unless marked)
- Chapman, W. W., et al. (2001). A simple algorithm for identifying negated findings and diseases in discharge summaries. *Journal of Biomedical Informatics*, 34(5), 301–310.
- Ben Abacha, A., Yim, W., Adams, G., Snider, N., & Yetisgen, M. (2023). Overview of the MEDIQA-Chat 2023 shared tasks on the summarization & generation of doctor-patient conversations. *Proceedings of the 5th Clinical NLP Workshop*, 503–513. https://doi.org/10.18653/v1/2023.clinicalnlp-1.52 (added by Opei, 2026-12-18)
- Gao, T., Yen, H., Yu, J., & Chen, D. (2023). Enabling large language models to generate text with citations. *Proceedings of EMNLP 2023*, 6465–6488. https://doi.org/10.18653/v1/2023.emnlp-main.398
- Krishna, K., Khosla, S., Bigham, J., & Lipton, Z. C. (2021). Generating SOAP notes from doctor-patient conversations using modular summarization techniques. *Proceedings of ACL-IJCNLP 2021*, 4958–4972. https://doi.org/10.18653/v1/2021.acl-long.384
- Kryściński, W., McCann, B., Xiong, C., & Socher, R. (2020). Evaluating the factual consistency of abstractive text summarization. *Proceedings of EMNLP 2020*, 9332–9346. https://doi.org/10.18653/v1/2020.emnlp-main.750 (added by Opei, 2026-12-18)
- Maynez, J., Narayan, S., Bohnet, B., & McDonald, R. (2020). On faithfulness and factuality in abstractive summarization. *Proceedings of ACL 2020*, 1906–1919. https://doi.org/10.18653/v1/2020.acl-main.173
- Min, S., Krishna, K., Lyu, X., Lewis, M., Yih, W., Koh, P. W., Iyyer, M., Zettlemoyer, L., & Hajishirzi, H. (2023). FActScore: Fine-grained atomic evaluation of factual precision in long form text generation. *Proceedings of EMNLP 2023*. https://arxiv.org/abs/2305.14251
- Sanni, M., Abdullahi, T., Kayande, D. D., et al. (2025). Afrispeech-Dialog: A benchmark dataset for spontaneous English conversations in healthcare and beyond. *Proceedings of NAACL 2025*, 8399–8417. https://doi.org/10.18653/v1/2025.naacl-long.426
- Tierney, A. A., Gayre, G., Hoberman, B., Mattern, B., Ballesca, M., Kipnis, P., Liu, V., & Lee, K. (2024). Ambient artificial intelligence scribes to alleviate the burden of clinical documentation. *NEJM Catalyst*, 5(3). https://doi.org/10.1056/CAT.23.0404
- Van Veen, D., Van Uden, C., Blankemeier, L., et al. (2024). Adapted large language models can outperform medical experts in clinical text summarization. *Nature Medicine*, 30, 1134–1142. https://doi.org/10.1038/s41591-024-02855-5
- Yim, W., Fu, Y., Ben Abacha, A., Snider, N., Lin, T., & Yetisgen, M. (2023). ACI-BENCH: A novel ambient clinical intelligence dataset for benchmarking automatic visit note generation. *Scientific Data*, 10. https://arxiv.org/abs/2306.02022

## Fairness in speech technology (Opei)
<!-- draft 1, 2026-12-18; sources opened 2026-12-15 (see §4 sources) -->
Recognition quality is unevenly shared: five commercial systems made almost twice as many errors for Black American
speakers as for white speakers (WER 0.35 vs 0.19; Koenecke et al., 2020) and Whisper invents phrases more often for speakers with aphasia (Koenecke et al., 2024). Such gaps are usually point estimates; with few speakers per accent, we follow Koehn's (2004) bootstrap but re-draw speakers, not clips, and claim a gap only when its interval excludes zero.

### Sources for the ASR, Ghanaian-language and fairness subsections (abstract pages opened 2026-12-18 unless marked)
- Azunre, P., Osei, S., Addo, S., et al. (2021). NLP for Ghanaian languages. arXiv:2103.15475. https://arxiv.org/abs/2103.15475
- Hu, E. J., et al. (2022). LoRA: Low-rank adaptation of large language models. *ICLR 2022*. https://arxiv.org/abs/2106.09685 (reading list)
- Koehn, P. (2004). Statistical significance tests for machine translation evaluation. *EMNLP 2004*. (reading list)
- Koenecke, A., et al. (2020). Racial disparities in automated speech recognition. *PNAS*, 117(14). (§4)
- Koenecke, A., et al. (2024). Careless Whisper: Speech-to-text hallucination harms. *ACM FAccT 2024*. (§4)
- Nahabwe, A., Kagumire, S., Musinguzi, D., et al. (2025). Benchmarking automatic speech recognition models for African languages. arXiv:2512.10968. https://arxiv.org/abs/2512.10968
- Olatunji, T., et al. (2023). AfriSpeech-200. *TACL*, 11. (dataset card read 2026-12-18)
- Radford, A., et al. (2023). Robust speech recognition via large-scale weak supervision. *ICML 2023*. (reading list)
- Pratap, V., et al. (2023). Scaling speech technology to 1,000+ languages. arXiv:2305.13516. https://arxiv.org/abs/2305.13516
- Ministry of Health, Ghana (2017). *Standard Treatment Guidelines*, 7th edition.

## The gap we fill
We found no study that combines accented English and Twi speech recognition, measured propagation of recognition
errors into a generated clinical note, and a sentence-level check of that note against the transcript, evaluated
separately for Twi. That combination, with fairness measured by speaker, is our contribution.

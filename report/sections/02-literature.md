# 2. Literature review

Owner: all, joined by Elise · Page budget: 1.25 · Status: skeleton

Every claim cites a source we read or an evidence file. Results stay TBD until they exist.

## African-accented clinical ASR (Perfect)
<!-- draft 1, 2026-12-18, written by Opei from sources already cited in this report; checked by: nobody yet -->
AfriSpeech-200 (Olatunji et al., 2023) provides 200 hours of read African-accented English, clinical and general, from
120 accents and 2,463 speakers (dataset card, read 2026-12-18), and benchmarks off-the-shelf recognisers on it. For African languages more broadly, pooling small datasets in multilingual models and pre-training on unlabelled audio both improve recognition (Ritchie et al., 2022), and a benchmark of Whisper, MMS, XLS-R and W2v-BERT on 13 African languages finds MMS most data-efficient in very low-resource settings and Whisper strongest once more data is available (Nahabwe et al., 2025). Whisper itself is a weakly supervised model trained on 680,000 hours of web audio (Radford et al.,
2023). LoRA (Hu et al., 2022) fine-tunes it cheaply by training small added matrices; we use it to ask whether a few accents' data generalises.
## Ghanaian-language speech technology (Elise)
<!-- draft 1, 2026-12-17, AI draft; checked by: nobody yet -->
Ghanaian-language technology has been held back by missing data rather than methods, which community groups such as NLP Ghana set out to change (Azunre et al., 2021). Meta's MMS trained one recogniser for 1,107 languages, mostly from religious readings, and reports that it "more than halves the word error rate of Whisper on 54
languages" of the FLEURS benchmark (Pratap et al., 2023). It ships a small adapter for Akan, so it can transcribe Twi
with no further training. UGSpeechData (Wiafe et al., 2025) released speech in five Ghanaian languages, recorded as
descriptions of culturally relevant images. Its Akan part has 18,787 transcribed clips (104.38 h) from 694 speakers (evidence/t1-akan-data-card.md). Neither resource is clinical talk, and on conversational Akan, MMS's error rate stops improving early as training data grows (Nahabwe et al., 2025). We use MMS as the
zero-shot Twi baseline and UGSpeechData for training and testing. (Facts from the dataset page; the paper was not accessible.)

## Clinical note generation and hallucination (Nana)
*Draft 1 (2026-12-17), checked by: nobody yet.*

Generating a SOAP note from a doctor–patient conversation is an established task with public benchmarks and shared tasks (Krishna et al., 2021; Yim et al., 2023; Ben Abacha et al., 2023). Large language models now do it well: physicians rated the best adapted models' summaries equivalent (45%) or superior (36%) to experts' (Van Veen et al., 2024), and AI scribes are in wide use (Tierney et al., 2024).

The central risk is unfaithful content. Annotators found "substantial amounts of hallucinated content" in every abstractive summariser studied by Maynez et al. (2020), and Van Veen et al. still report fabricated information. In a clinical note, one invented dose or reversed negation can cause harm. Detectors check a summary against its source with a trained consistency classifier (Kryściński et al., 2020), check each atomic fact against a trusted source (Min et al., 2023), as our evaluator does with gold facts, or, without any source, test whether repeated samples agree (Manakul et al., 2023). Our grounding check is the source-based kind, but uses transparent rules that a doctor can follow. Model-written citations are often incomplete (Gao et al., 2023), so we verify the note generator's turn citations rather than trust them.

Most of this work assumes clean input. Sanni et al. (2025) report a drop of more than 10% when ASR meets African-accented conversations, and that ASR errors affect downstream LLM medical summaries. Negation, long difficult in clinical text (Chapman et al., 2001), is harder still when spoken in Twi.

### Sources for this subsection (abstract pages opened 2026-12-17 unless marked)
- Chapman, W. W., et al. (2001). A simple algorithm for identifying negated findings and diseases in discharge summaries. *Journal of Biomedical Informatics*, 34(5), 301–310.
- Ben Abacha, A., Yim, W., Adams, G., Snider, N., & Yetisgen, M. (2023). Overview of the MEDIQA-Chat 2023 shared tasks on the summarization & generation of doctor-patient conversations. *Proceedings of the 5th Clinical NLP Workshop*, 503–513. https://doi.org/10.18653/v1/2023.clinicalnlp-1.52 (added by Opei, 2026-12-18)
- Gao, T., Yen, H., Yu, J., & Chen, D. (2023). Enabling large language models to generate text with citations. *Proceedings of EMNLP 2023*, 6465–6488. https://doi.org/10.18653/v1/2023.emnlp-main.398
- Krishna, K., Khosla, S., Bigham, J., & Lipton, Z. C. (2021). Generating SOAP notes from doctor-patient conversations using modular summarization techniques. *Proceedings of ACL-IJCNLP 2021*, 4958–4972. https://doi.org/10.18653/v1/2021.acl-long.384
- Kryściński, W., McCann, B., Xiong, C., & Socher, R. (2020). Evaluating the factual consistency of abstractive text summarization. *Proceedings of EMNLP 2020*, 9332–9346. https://doi.org/10.18653/v1/2020.emnlp-main.750 (added by Opei, 2026-12-18)
- Manakul, P., Liusie, A., & Gales, M. (2023). SelfCheckGPT: Zero-resource black-box hallucination detection for generative large language models. *Proceedings of EMNLP 2023*, 9004–9017. https://doi.org/10.18653/v1/2023.emnlp-main.557 (added by Opei, 2026-12-18)
- Maynez, J., Narayan, S., Bohnet, B., & McDonald, R. (2020). On faithfulness and factuality in abstractive summarization. *Proceedings of ACL 2020*, 1906–1919. https://doi.org/10.18653/v1/2020.acl-main.173
- Min, S., Krishna, K., Lyu, X., Lewis, M., Yih, W., Koh, P. W., Iyyer, M., Zettlemoyer, L., & Hajishirzi, H. (2023). FActScore: Fine-grained atomic evaluation of factual precision in long form text generation. *Proceedings of EMNLP 2023*. https://arxiv.org/abs/2305.14251
- Sanni, M., Abdullahi, T., Kayande, D. D., et al. (2025). Afrispeech-Dialog: A benchmark dataset for spontaneous English conversations in healthcare and beyond. *Proceedings of NAACL 2025*, 8399–8417. https://doi.org/10.18653/v1/2025.naacl-long.426
- Tierney, A. A., Gayre, G., Hoberman, B., Mattern, B., Ballesca, M., Kipnis, P., Liu, V., & Lee, K. (2024). Ambient artificial intelligence scribes to alleviate the burden of clinical documentation. *NEJM Catalyst*, 5(3). https://doi.org/10.1056/CAT.23.0404
- Van Veen, D., Van Uden, C., Blankemeier, L., et al. (2024). Adapted large language models can outperform medical experts in clinical text summarization. *Nature Medicine*, 30, 1134–1142. https://doi.org/10.1038/s41591-024-02855-5
- Yim, W., Fu, Y., Ben Abacha, A., Snider, N., Lin, T., & Yetisgen, M. (2023). ACI-BENCH: A novel ambient clinical intelligence dataset for benchmarking automatic visit note generation. *Scientific Data*, 10. https://arxiv.org/abs/2306.02022

## Fairness in speech technology (Opei)
<!-- draft 1, 2026-12-18; sources opened 2026-12-15 (see §4 sources) -->
Recognition quality is unevenly shared: five commercial systems made almost twice as many errors for Black American
speakers as for white speakers (average WER 0.35 vs 0.19; Koenecke et al., 2020), a Dutch system was measurably worse for non-native and regional accents, children and older speakers (Feng et al., 2021), and Whisper invents phrases more often for speakers with aphasia (Koenecke et al., 2024). Such gaps are
usually reported as point estimates on a few groups; with few speakers per accent, we follow the bootstrap practice
of Koehn (2004) but re-draw speakers, not clips, so that a gap is only claimed when its interval excludes zero.
### Sources for the ASR, Ghanaian-language and fairness subsections (abstract pages opened 2026-12-18 unless marked)
- Azunre, P., Osei, S., Addo, S., et al. (2021). NLP for Ghanaian languages. arXiv:2103.15475. https://arxiv.org/abs/2103.15475
- Feng, S., Kudina, O., Halpern, B. M., & Scharenborg, O. (2021). Quantifying bias in automatic speech recognition. arXiv:2103.15122. https://arxiv.org/abs/2103.15122
- Hu, E. J., et al. (2022). LoRA: Low-rank adaptation of large language models. *ICLR 2022*. https://arxiv.org/abs/2106.09685 (reading list)
- Koehn, P. (2004). Statistical significance tests for machine translation evaluation. *EMNLP 2004*. (reading list)
- Koenecke, A., et al. (2020). Racial disparities in automated speech recognition. *PNAS*, 117(14). (§4)
- Koenecke, A., et al. (2024). Careless Whisper: Speech-to-text hallucination harms. *ACM FAccT 2024*. (§4)
- Nahabwe, A., Kagumire, S., Musinguzi, D., et al. (2025). Benchmarking automatic speech recognition models for African languages. arXiv:2512.10968. https://arxiv.org/abs/2512.10968
- Olatunji, T., et al. (2023). AfriSpeech-200. *TACL*, 11. (dataset card read 2026-12-18)
- Radford, A., et al. (2023). Robust speech recognition via large-scale weak supervision. *ICML 2023*. (reading list)
- Pratap, V., et al. (2023). Scaling speech technology to 1,000+ languages. arXiv:2305.13516. https://arxiv.org/abs/2305.13516
- Ministry of Health, Ghana (2017). *Standard Treatment Guidelines*, 7th edition.
- Ritchie, S., Cheng, Y.-C., Chen, M., Mathews, R., van Esch, D., Li, B., & Sim, K. C. (2022). Large vocabulary speech recognition for languages of Africa: Multilingual modeling and self-supervised learning. arXiv:2208.03067. https://arxiv.org/abs/2208.03067

## The gap we fill
We found no study that combines accented English and Twi speech recognition, measured propagation of recognition
errors into a generated clinical note, and a sentence-level check of that note against the transcript, evaluated
separately for Twi. That combination, with fairness measured by speaker, is our contribution.

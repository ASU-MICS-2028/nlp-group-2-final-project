# 2. Literature review

Owner: all, joined by Elise · Page budget: 1.25 · Status: skeleton

Every claim cites a source we read or an evidence file. Results stay TBD until they exist.

## African-accented clinical ASR (Perfect)
<!-- draft 1, 2026-12-18, written by Opei from sources already cited in this report; checked by: nobody yet -->
AfriSpeech-200 (Olatunji et al., 2023) provides 200 hours of read African-accented English, clinical and general, from
120 accents and 2,463 speakers (dataset card, read 2026-12-18), and benchmarks off-the-shelf recognisers on it. Whisper itself is a weakly supervised model trained on 680,000 hours of web audio (Radford et al.,
2023). Low-rank adaptation (LoRA; Hu et al., 2022) fine-tunes such a model by training small added matrices while the
original weights stay frozen, which fits a laptop or free GPU; we use it to ask whether a few accents' data generalises.
## Ghanaian-language speech technology (Elise)
<!-- draft 1, 2026-12-17, AI draft; checked by: nobody yet -->
Ghanaian-language speech technology has been held back by missing data rather than methods. Meta's MMS trained one recogniser for 1,107 languages, mostly from religious readings, and reports that it "more than halves the word error rate of Whisper on 54
languages" of the FLEURS benchmark (Pratap et al., 2023). It ships a small adapter for Akan, so it can transcribe Twi
with no further training. Whisper itself, trained on far more labelled audio (Radford et al., 2023), has no Akan or
Twi language option (evidence/f0-feasibility-checks.md, Check 5). UGSpeechData (Wiafe et al., 2025) released speech in five Ghanaian languages, recorded as
descriptions of culturally relevant images. Its Akan part has 18,787 transcribed clips (104.38 h) from 694 speakers (evidence/t1-akan-data-card.md). Neither resource is clinical talk. We use MMS as the
zero-shot Twi baseline and UGSpeechData for training and testing. (The paper was not accessible to us; these facts come from the dataset page and our own count.)

## Clinical note generation and hallucination (Nana)
*Draft 1 (2026-12-17), checked by: nobody yet.*

Generating a SOAP note from a doctor–patient conversation is an established task (Krishna et al., 2021; ACI-Bench, Yim et al., 2023). Large language models now do this well: physicians rated the best adapted models' clinical summaries equivalent (45%) or superior (36%) to experts' (Van Veen et al., 2024), and ambient AI scribes are already in wide use (Tierney et al., 2024).

The central risk is unfaithful content. Annotators found "substantial amounts of hallucinated content" in every abstractive summariser studied by Maynez et al. (2020), and Van Veen et al. still report fabricated information. In a clinical note, one invented dose or reversed negation can cause harm. Fact-level evaluation checks each atomic fact against a trusted source (Min et al., 2023), as our evaluator does with gold key facts. Model-written citations are often incomplete (Gao et al., 2023), so we verify the note generator's turn citations rather than trust them.

Most of this work assumes clean input. Sanni et al. (2025) report a drop of more than 10% when ASR meets African-accented conversations, and that ASR errors affect downstream LLM medical summaries. Negation, long difficult in clinical text (Chapman et al., 2001), is harder still when spoken in Twi.

### Sources for this subsection (abstract pages opened 2026-12-17 unless marked)
- Chapman, W. W., et al. (2001). A simple algorithm for identifying negated findings and diseases in discharge summaries. *Journal of Biomedical Informatics*, 34(5), 301–310.
- Gao, T., Yen, H., Yu, J., & Chen, D. (2023). Enabling large language models to generate text with citations. *Proceedings of EMNLP 2023*, 6465–6488. https://doi.org/10.18653/v1/2023.emnlp-main.398
- Krishna, K., Khosla, S., Bigham, J., & Lipton, Z. C. (2021). Generating SOAP notes from doctor-patient conversations using modular summarization techniques. *Proceedings of ACL-IJCNLP 2021*, 4958–4972. https://doi.org/10.18653/v1/2021.acl-long.384
- Maynez, J., Narayan, S., Bohnet, B., & McDonald, R. (2020). On faithfulness and factuality in abstractive summarization. *Proceedings of ACL 2020*, 1906–1919. https://doi.org/10.18653/v1/2020.acl-main.173
- Min, S., Krishna, K., Lyu, X., Lewis, M., Yih, W., Koh, P. W., Iyyer, M., Zettlemoyer, L., & Hajishirzi, H. (2023). FActScore: Fine-grained atomic evaluation of factual precision in long form text generation. *Proceedings of EMNLP 2023*. https://arxiv.org/abs/2305.14251
- Sanni, M., Abdullahi, T., Kayande, D. D., et al. (2025). Afrispeech-Dialog: A benchmark dataset for spontaneous English conversations in healthcare and beyond. *Proceedings of NAACL 2025*, 8399–8417. https://doi.org/10.18653/v1/2025.naacl-long.426
- Tierney, A. A., Gayre, G., Hoberman, B., Mattern, B., Ballesca, M., Kipnis, P., Liu, V., & Lee, K. (2024). Ambient artificial intelligence scribes to alleviate the burden of clinical documentation. *NEJM Catalyst*, 5(3). https://doi.org/10.1056/CAT.23.0404
- Van Veen, D., Van Uden, C., Blankemeier, L., et al. (2024). Adapted large language models can outperform medical experts in clinical text summarization. *Nature Medicine*, 30, 1134–1142. https://doi.org/10.1038/s41591-024-02855-5
- Yim, W., Fu, Y., Ben Abacha, A., Snider, N., Lin, T., & Yetisgen, M. (2023). ACI-BENCH: A novel ambient clinical intelligence dataset for benchmarking automatic visit note generation. *Scientific Data*, 10. https://arxiv.org/abs/2306.02022

## Fairness in speech technology (Opei)
<!-- draft 1, 2026-12-18; sources opened 2026-12-15 (see §4 sources) -->
Recognition quality is unevenly shared: five commercial systems made almost twice as many errors for Black American
speakers as for white speakers (average WER 0.35 vs 0.19; Koenecke et al., 2020), and Whisper invents phrases more often for speakers with aphasia (Koenecke et al., 2024). Such gaps are
usually reported as point estimates on a few groups; with few speakers per accent, we follow the bootstrap practice
of Koehn (2004) but re-draw speakers, not clips, so that a gap is only claimed when its interval excludes zero.
Sources (ASR and fairness subsections): Olatunji et al. (2023), TACL 11; Radford et al. (2023), ICML; Hu et al.
(2022), ICLR; Koenecke et al. (2020), PNAS 117(14); Koenecke et al. (2024), ACM FAccT; Koehn (2004), EMNLP
(knowledge/reading-list.md).

## The gap we fill
We found no study that combines accented English and Twi speech recognition, measured propagation of recognition
errors into a generated clinical note, and a sentence-level check of that note against the transcript, evaluated
separately for Twi.

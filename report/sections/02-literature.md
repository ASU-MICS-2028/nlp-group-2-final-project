# 2. Literature review

Owner: all, joined by Elise · Page budget: 1.25 · Status: skeleton

Every claim cites a source we read or an evidence file. Results stay TBD until they exist.

## African-accented clinical ASR (Perfect)
## Ghanaian-language speech technology (Elise)
<!-- draft 1, 2026-12-17, AI draft; checked by: nobody yet -->
Speech technology for Ghanaian languages has long been held back by missing data rather than missing methods. Two
recent resources change this. Meta's MMS project trained one speech recognition model for 1,107 languages, mostly
from readings of religious texts, and reports that it "more than halves the word error rate of Whisper on 54
languages" of the FLEURS benchmark (Pratap et al., 2023). It ships a small adapter for Akan, so it can transcribe Twi
with no further training. Whisper itself, trained on far more labelled audio (Radford et al., 2023), has no Akan or
Twi language option (evidence/f0-feasibility-checks.md, Check 5). On the data side, UGSpeechData (Wiafe et al., 2025)
released speech in Akan, Ewe, Dagbani, Dagaare and Ikposo, recorded by speakers describing culturally relevant
images. Its Akan part has 18,787 transcribed clips (104.38 h) from 694 speakers, with more male than female audio
and most clips recorded outside a studio (evidence/t1-akan-data-card.md). This is spontaneous description, not
religious reading and not clinical talk, so neither resource matches a doctor-patient consultation. We use MMS as the
zero-shot Twi baseline and UGSpeechData for training and testing, split by speaker. The dataset's two official
licence statements disagree (CC BY 4.0 vs CC BY-NC-ND 4.0), so we follow the stricter one
(evidence/DATA-LICENCE.md). *(check: the Wiafe et al. paper itself was not readable to us (publisher blocked
access); the facts above come from the dataset page and our own count, not the paper.)*

## Clinical note generation and hallucination (Nana)
*Draft 1 (2026-12-17), checked by: nobody yet.*

Generating a structured note from a doctor–patient conversation is an established task. Krishna et al. (2021) build SOAP notes section by section from extracted utterances, gaining 8 ROUGE-1 points and more factual sentences over a purely abstractive model, and ACI-Bench (Yim et al., 2023) provides a public benchmark. Large language models now do this well: ten physicians rated the best adapted models' clinical summaries equivalent (45%) or superior (36%) to those of medical experts (Van Veen et al., 2024), and one health system reports ambient AI scribes used by 3,442 physicians in up to 303,266 encounters within ten weeks (Tierney et al., 2024).

The central risk is unfaithful content. Annotators found "substantial amounts of hallucinated content" in every abstractive summariser studied by Maynez et al. (2020), and Van Veen et al. still report fabricated information. In a clinical note, one invented dose or reversed negation can cause harm, so clinical evaluations now grade errors by their potential for harm (Asgari et al., 2025 *(check)*). Fact-level evaluation checks each atomic fact against a trusted source (Min et al., 2023), as our evaluator does with gold key facts. Asking models to cite their sources helps less than it seems: on ELI5, even the best models lack complete citation support 50% of the time (Gao et al., 2023). We therefore verify the note generator's turn citations rather than trust them.

Most of this work assumes clean input. Sanni et al. (2025) report a drop of more than 10% when ASR meets African-accented rather than native-accented conversations, and show that ASR errors affect downstream LLM medical summaries. Negation, long difficult in clinical text (Chapman et al., 2001), is harder still when spoken in Twi. We found no study combining accented English and Twi speech, error propagation into the note, and a sentence-level grounding check.

### Sources for this subsection (abstract pages opened 2026-12-17 unless marked)
- Asgari, E., et al. (2025). A framework to assess clinical safety and hallucination rates of LLMs for medical text summarisation. *npj Digital Medicine*, 8, 274. https://doi.org/10.1038/s41746-025-01670-7 *(check: full text not accessible to us; no figures from it are used)*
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
## The gap we fill

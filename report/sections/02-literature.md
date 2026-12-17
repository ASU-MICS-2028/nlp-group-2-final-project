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
## Fairness in speech technology (Opei)
## The gap we fill

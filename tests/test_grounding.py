"""Tests for the N2 grounding check (src/notes/grounding.py). Turns are small hand-made examples in the
style of the consultation scripts (fictional)."""

from notes.grounding import check_note, check_sentence, clauses, numbers_in, tokens

DRUGS = frozenset({"amlodipine", "nifedipine", "paracetamol", "artemether", "lumefantrine", "artesunate", "amodiaquine"})
TURNS = [
    {"turn_id": 1, "speaker": "doctor", "language": "en", "text": "Do you have chest pain or swelling of your legs?"},
    {"turn_id": 2, "speaker": "patient", "language": "tw", "text": "Daabi, me koko nyɛ me ya. Me nan nso mmɔtɔ.",
     "gloss_en": "No, my chest does not hurt. My legs are not swollen either."},
    {"turn_id": 3, "speaker": "doctor", "language": "en", "text": "Your blood pressure today is 168 over 100."},
    {"turn_id": 4, "speaker": "doctor", "language": "en", "text": "I will increase amlodipine to 10 mg once daily."},
    {"turn_id": 5, "speaker": "patient", "language": "tw", "text": "Me ho yɛ, nanso me tiri yɛ me ya anɔpa biara.",
     "gloss_en": "I am fine, but my head hurts every morning."},
    {"turn_id": 6, "speaker": "doctor", "language": "en", "text": "Have you vomited, or had diarrhoea?"},
    {"turn_id": 7, "speaker": "doctor", "language": "en", "text": "Give artemether-lumefantrine, four tablets twice a day for three days."},
    {"turn_id": 8, "speaker": "doctor", "language": "en", "text": "Drink water. Come back if you cannot drink."},
]
BY_ID = {t["turn_id"]: t for t in TURNS}


def check(text, cites, **kw):
    return check_sentence({"id": "s", "text": text, "supported_by": cites}, BY_ID, drugs=DRUGS, **kw)


# ---- helpers ----
def test_tokens_split_hyphen_and_slash():
    assert tokens("Artemether-lumefantrine 168/100 mmHg, 38.9 °C.") == ["artemether", "lumefantrine", "168", "100", "mmhg", "38.9", "c"]


def test_numbers_in_reads_digits_and_words():
    assert numbers_in(tokens("four tablets for three days, 168 over 100, twenty four hours, 38.9")) == {"4", "3", "168", "100", "24", "38.9"}


def test_negation_scope_forward_and_backward_and_answer_word():
    c = clauses("No, my chest does not hurt.")[0]          # "No," is an answer word; "not" reaches back to "chest"
    assert "chest" in [c.words[i] for i in c.negated]
    c = clauses("No, my period came two weeks ago.")[0]    # answer word only: nothing negated
    assert not c.negated
    c = clauses("set an alarm so you do not forget")[0]    # "alarm" is 4 words before "not": outside the scope
    assert "alarm" not in [c.words[i] for i in c.negated]


# ---- tier a ----
def test_planted_invented_sentence_without_citation_is_flagged():   # PLAN N2 done-when
    v = check("Non-smoker; drinks no alcohol.", [])
    assert v.verdict == "flagged" and v.reasons == ["no citation"]


def test_citation_to_missing_turn_is_flagged():
    assert check("Blood pressure 168/100 mmHg.", [99]).verdict == "flagged"


def test_tier_a_only_passes_a_wrong_number():
    assert check("Blood pressure 188/100 mmHg.", [3], tiers="a").verdict == "supported"


# ---- tier b: numbers, drugs ----
def test_true_sentence_with_number_words_is_supported():
    assert check("Artemether-lumefantrine, 4 tablets twice daily for 3 days.", [7]).verdict == "supported"


def test_wrong_finding_and_wrong_dose_are_flagged():
    v = check("Blood pressure 188/100 mmHg.", [3])
    assert v.verdict == "flagged" and "number 188 not in cited turns" in v.reasons
    assert check("Increase amlodipine to 20 mg once daily.", [4]).verdict == "flagged"


def test_wrong_drug_is_flagged():
    v = check("Increase nifedipine to 10 mg once daily.", [4])
    assert v.verdict == "flagged" and "drug 'nifedipine' not in cited turns" in v.reasons


# ---- tier b: polarity with Twi "daabi" + question context ----
def test_true_negative_from_twi_no_answer_is_supported():
    assert check("No chest pain; no leg swelling.", [2]).verdict == "supported"


def test_negation_flip_on_twi_no_answer_is_flagged_without_translation():
    v = check("Chest pain; no leg swelling.", [2])
    assert v.verdict == "flagged" and any("'chest' is positive here" in r for r in v.reasons)


def test_negation_flip_is_also_flagged_with_gloss():
    assert check("Chest pain; no leg swelling.", [2], use_gloss=True).verdict == "flagged"


def test_conditional_advice_is_not_a_polarity_clash():
    assert check("Return if unable to drink.", [8]).verdict == "supported"


# ---- tier b: what cannot be read ----
def test_twi_statement_is_unverifiable_without_gloss_and_supported_with_it():
    assert check("Morning headaches.", [5]).verdict == "unverifiable"
    assert check("Morning headaches.", [5], use_gloss=True).verdict == "supported"


def test_a_question_alone_does_not_support_a_sentence():
    v = check("No diarrhoea.", [6])
    assert v.verdict == "flagged" and any("content words" in r for r in v.reasons)


def test_sentence_citing_unrelated_turn_is_flagged_by_coverage():
    assert check("Chest X-ray clear.", [3]).verdict == "flagged"


def test_check_note_keeps_order_and_ids():
    note = [{"id": "s1", "text": "Blood pressure 168/100 mmHg.", "supported_by": [3]},
            {"id": "s2", "text": "Widal test positive.", "supported_by": []}]
    out = check_note(note, TURNS, drugs=DRUGS)
    assert [(v.sentence_id, v.verdict) for v in out] == [("s1", "supported"), ("s2", "flagged")]


def test_empty_sentence_does_not_crash():
    assert check("", [3]).verdict == "supported"

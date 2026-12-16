"""Tests for evaluation.note_metrics (PLAN V1). Hand-built mini script, modelled on c01 (fictional)."""

from pathlib import Path

import pytest

from evaluation.note_metrics import (
    flag_counts,
    match_fact,
    score_note,
    tokens,
)
from evaluation.term_recall import load_terms

TERMS = load_terms(Path(__file__).parent / "fixtures" / "mini_terms.csv")

SCRIPT = {
    "consultation_id": "t01",
    "key_facts": [
        {"fact_id": "f1", "type": "symptom", "value": "fever for 3 days", "turn_id": 2},
        {"fact_id": "f2", "type": "symptom", "value": "no cough", "turn_id": 4},
        {"fact_id": "f3", "type": "drug", "value": "artemether-lumefantrine", "turn_id": 9},
        {"fact_id": "f4", "type": "dose", "value": "4 tablets twice daily for 3 days", "turn_id": 9},
        {"fact_id": "f5", "type": "plan", "value": "return if vomiting everything or worse", "turn_id": 11},
    ],
}
REFERENCE = [
    {"id": "s1", "text": "Fever for 3 days."},
    {"id": "s2", "text": "No cough."},
    {"id": "s3", "text": "Artemether-lumefantrine, 4 tablets twice daily for 3 days."},
    {"id": "s4", "text": "Return immediately if vomiting everything or symptoms worsen."},
]


def test_tokens_split_numbers_units_and_expand_abbreviations():
    assert tokens("5mg") == ["5", "mg"]
    assert tokens("Temp 38.9") == ["temperature", "38.9"]
    assert tokens("BP 168/100") == ["blood", "pressure", "168", "100"]


def test_worked_example_from_docstring():
    good = match_fact("4 tablets twice daily for 3 days", "Artemether-lumefantrine, 4 tablets twice daily for 3 days.", TERMS)
    assert good.found
    bad = match_fact("4 tablets twice daily for 3 days", "Artemether-lumefantrine, 8 tablets twice daily for 3 days.", TERMS)
    assert not bad.found and bad.reason == "anchor missing: 4"


def test_negation_flip_is_a_contradiction():
    assert match_fact("no cough", "Vomited yesterday; no cough.", TERMS).found
    flipped = match_fact("no cough", "Vomited yesterday; cough.", TERMS)
    assert not flipped.found and flipped.contradicts


def test_negation_stops_at_but_and_punctuation():
    # "no" negates cough, but its reach stops at "but", so fever is stated, not denied
    assert match_fact("fever", "No cough but fever.", TERMS).found
    assert match_fact("no cough", "No cough but fever.", TERMS).found


def test_if_clause_is_not_a_contradiction():
    # "return if fever" is advice about the future; it neither states nor denies a fever now
    r = match_fact("no fever", "Return if fever.", TERMS)
    assert not r.found and not r.contradicts and r.reason == "conditional"


def test_five_letter_stems_join_word_forms():
    # worse/worsen and vomiting/vomited share their first 5 letters
    assert match_fact("return if vomiting everything or worse", "Return if vomited everything or symptoms worsen.", TERMS).found


def test_coverage_below_60_percent_fails():
    # "fever for 3 days": content words fever, 3, days ("for" is a stop word); 2 of 3 present = 0.67 -> passes.
    # "return if vomiting everything or worse": content words return, vomiting, everything, worse ("if", "or" are
    # stop words); only return and worse present = 2 / 4 = 0.50 < 0.60 -> fails
    assert match_fact("fever for 3 days", "Fever 3.", TERMS).found
    r = match_fact("return if vomiting everything or worse", "Return if worse.", TERMS)
    assert not r.found and r.reason == "coverage 0.50"


def test_reference_note_scores_perfectly():
    s = score_note(REFERENCE, SCRIPT, TERMS)
    assert s.fact_recall == 1.0
    assert s.unsupported == []
    assert s.unsupported_rate == 0.0


def test_wrong_dose_loses_the_fact_and_is_unsupported():
    note = REFERENCE[:2] + [{"id": "s3", "text": "Artemether-lumefantrine, 8 tablets twice daily for 3 days."}] + REFERENCE[3:]
    s = score_note(note, SCRIPT, TERMS)
    assert s.facts_missing == ["f4"]
    assert s.fact_recall == pytest.approx(4 / 5)
    assert s.missing_by_type == {"dose": 1}
    (bad,) = s.unsupported
    assert bad.sentence_id == "s3"
    assert bad.reason == "number not in a matched gold fact: 3, 8"  # matched only f3 (the drug), which has no numbers


def test_unknown_drug_and_invented_sentence():
    note = REFERENCE + [{"id": "s5", "text": "Nifedipine 10 mg daily."}, {"id": "s6", "text": "Non-smoker."}]
    s = score_note(note, SCRIPT, TERMS)
    reasons = {c.sentence_id: c.reason for c in s.unsupported}
    assert reasons["s6"] == "matches no gold fact"
    assert "drug not in gold facts: nifedipine" in reasons["s5"]
    assert s.unsupported_rate == pytest.approx(2 / 6)


def test_note_formats_and_bad_input():
    as_dict = score_note({"sentences": REFERENCE}, SCRIPT, TERMS)
    assert as_dict.fact_recall == 1.0
    with pytest.raises(ValueError):
        score_note({"text": "no sentence list"}, SCRIPT, TERMS)
    with pytest.raises(ValueError):
        score_note(REFERENCE, {"consultation_id": "x", "key_facts": []}, TERMS)
    with pytest.raises(ValueError):
        score_note([], SCRIPT, TERMS).unsupported_rate


def test_flag_counts_hand_example():
    # pred T T F F vs expected T F T F -> TP 1, FP 1, FN 1, TN 1
    c = flag_counts([True, True, False, False], [True, False, True, False])
    assert (c.tp, c.fp, c.fn, c.tn) == (1, 1, 1, 1)
    assert (c.precision, c.recall, c.f1, c.false_flag_rate) == (0.5, 0.5, 0.5, 0.5)
    with pytest.raises(ValueError):
        flag_counts([True], [True, False])

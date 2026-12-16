"""Tests for evaluation.term_recall (PLAN V1). Uses tests/fixtures/mini_terms.csv, not the real 1,325-term list."""

from pathlib import Path

import pytest

from evaluation.term_recall import (
    corpus_recall,
    dose_recall,
    find_doses,
    find_terms,
    load_terms,
    term_recall,
)

TERMS = load_terms(Path(__file__).parent / "fixtures" / "mini_terms.csv")


def test_worked_example_from_docstring():
    # reference terms: amlodipine, headache (2); hypothesis keeps only headache -> 1 / 2
    r = term_recall("amlodipine for the headache", "am a lot of being for the headache", TERMS)
    assert (r.hits, r.total) == (1, 2)
    assert r.recall == pytest.approx(0.5)
    assert r.missed == {"amlodipine": 1}


def test_longest_match_wins():
    # "blood pressure" is one term; the second "blood" is a separate term
    assert find_terms("Blood pressure high, blood in urine", TERMS) == {"blood pressure": 1, "blood": 1}


def test_a_term_said_twice_must_be_heard_twice():
    r = term_recall("amlodipine then amlodipine", "amlodipine", TERMS)
    assert (r.hits, r.total) == (1, 2)


def test_hyphen_and_space_are_the_same():
    r = term_recall("Artemether-lumefantrine twice daily", "artemether lumefantrine twice daily", TERMS)
    assert (r.hits, r.total) == (1, 1)


def test_category_filter_drug_only():
    r = term_recall("amlodipine for headache", "nifedipine for headache", TERMS, category="drug")
    assert (r.hits, r.total) == (0, 1)


def test_dose_needs_number_and_unit():
    # "10 mg" said, "1 mg" written: the unit was heard, the dose was not -> 0 / 1
    assert find_doses("amlodipine 10 mg once daily", TERMS) == {"10 mg": 1}
    r = dose_recall("amlodipine 10 mg once daily", "amlodipine 1 mg once daily", TERMS)
    assert (r.hits, r.total) == (0, 1)


def test_corpus_recall_adds_before_dividing():
    pairs = [("amlodipine and fever", "amlodipine and fever"), ("cough", "")]
    r = corpus_recall(pairs, TERMS)
    assert (r.hits, r.total) == (2, 3)
    d = corpus_recall([("4 tablets", "4 tablets"), ("1 g", "1 mg")], TERMS, kind="dose")
    assert (d.hits, d.total) == (1, 2)


def test_no_terms_in_reference_raises():
    with pytest.raises(ValueError):
        term_recall("the patient is well", "the patient is well", TERMS).recall


def test_missing_file_and_bad_columns(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_terms(tmp_path / "nope.csv")
    bad = tmp_path / "bad.csv"
    bad.write_text("word,kind\nfever,symptom\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_terms(bad)

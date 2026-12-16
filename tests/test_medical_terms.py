"""Checks on the medical term list (V1): it must match how our WER code splits text, or recall is wrong."""
import csv
from pathlib import Path

from evaluation.wer import words

TERMS_DIR = Path(__file__).resolve().parents[1] / "src" / "evaluation"


def load_txt() -> list[str]:
    return (TERMS_DIR / "medical_terms.txt").read_text(encoding="utf-8").split("\n")[:-1]


def test_every_term_survives_wer_normalisation_unchanged():
    # If normalise() would change or split a term, that term could never match a transcript word.
    bad = [t for t in load_txt() if words(t) != [t]]
    assert bad == []


def test_terms_are_unique_and_have_no_digits():
    terms = load_txt()
    assert len(terms) == len(set(terms))
    assert not [t for t in terms if any(ch.isdigit() for ch in t)]


def test_csv_and_txt_hold_the_same_terms():
    rows = list(csv.DictReader((TERMS_DIR / "medical_terms.csv").open(encoding="utf-8")))
    assert [r["term"] for r in rows] == load_txt()
    assert all(r["category"] and r["source"] for r in rows)


def test_key_drugs_from_script_c01_are_listed():
    terms = set(load_txt())
    assert {"artemether", "lumefantrine", "paracetamol", "malaria"} <= terms

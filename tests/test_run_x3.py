"""Tests for evaluation.run_x3 (PLAN V3, X3). Mini fictional script; hand-checked expectations."""

import json
from pathlib import Path

import pytest

from evaluation.note_metrics import tokens
from evaluation.run_x3 import fact_survival, notes_table, parse_name, survival_table
from evaluation.term_recall import load_terms

TERMS = load_terms(Path(__file__).parent / "fixtures" / "mini_terms.csv")
SCRIPT = {
    "consultation_id": "c01",
    "turns": [
        {"turn_id": 1, "speaker": "patient", "language": "tw", "text": "Atiridii ayɛ me nnansa."},
        {"turn_id": 2, "speaker": "doctor", "language": "en", "text": "Take paracetamol, four tablets twice a day."},
    ],
    "key_facts": [
        {"fact_id": "f1", "type": "symptom", "value": "fever for 3 days", "turn_id": 1},
        {"fact_id": "f2", "type": "dose", "value": "4 tablets twice daily", "turn_id": 2},
        {"fact_id": "f3", "type": "drug", "value": "paracetamol", "turn_id": 2},
    ],
    "reference_note": [
        {"id": "s1", "section": "subjective", "text": "Fever for 3 days.", "supported_by": [1]},
        {"id": "s2", "section": "plan", "text": "Paracetamol 4 tablets twice daily.", "supported_by": [2]},
    ],
}


def test_number_words_and_phrases_become_note_wording():
    assert tokens("four tablets twice a day") == ["4", "tablets", "twice", "daily"]


def test_fact_survival_counts_readable_lost_and_twi():
    # f1 is said in Twi: not checkable in English words. f2 ("four ... twice a day") and f3 are readable.
    same = fact_survival(SCRIPT, SCRIPT["turns"], TERMS)
    assert (same.readable_gold, same.readable_damaged, same.not_checkable) == (2, 2, 1)
    damaged = [SCRIPT["turns"][0], {**SCRIPT["turns"][1], "text": "take paracetamol for tablets twice a day"}]
    lost = fact_survival(SCRIPT, damaged, TERMS)
    assert (lost.readable_gold, lost.readable_damaged) == (2, 1)  # "four" -> "for": the dose is gone, the drug is not
    with pytest.raises(ValueError):
        fact_survival(SCRIPT, SCRIPT["turns"][:1], TERMS)


def test_parse_name():
    assert parse_name(Path("c03_wer0.20_seed2.json")) == ("c03", 0.2, 2)
    with pytest.raises(ValueError):
        parse_name(Path("c03.json"))


def test_tables_from_files(tmp_path):
    scripts = {"c01": SCRIPT}
    for seed in (1, 2):
        (tmp_path / f"c01_wer0.00_seed{seed}.json").write_text(json.dumps({"turns": SCRIPT["turns"]}), "utf-8")
    survival = survival_table(scripts, tmp_path, TERMS)
    assert survival[2] == "0.00 | 2 | 4 | 4 | 1.0000 [1.0000, 1.0000] | 2"
    notes = tmp_path / "notes"
    notes.mkdir()
    for seed in (1, 2):
        (notes / f"c01_wer0.00_seed{seed}.json").write_text(json.dumps(SCRIPT["reference_note"]), "utf-8")
    table = notes_table(scripts, notes, TERMS)
    assert table[2] == "0.00 | 2 | 1.0000 [1.0000, 1.0000] | 0.0000 [0.0000, 0.0000]"
    with pytest.raises(FileNotFoundError):
        notes_table(scripts, tmp_path / "empty", TERMS)

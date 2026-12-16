"""Checks for the consultation-script checker (PLAN N3): good script, each kind of mistake, bad files."""

import copy
import json
from pathlib import Path

import pytest

from notes.scripts import check_script, load_script, main

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "data_scripts" / "consultations"

GOOD = {
    "consultation_id": "c99",
    "fictional": True,
    "turns": [
        {"turn_id": 1, "speaker": "doctor", "language": "en", "text": "How long have you had the fever?"},
        {"turn_id": 2, "speaker": "patient", "language": "tw", "text": "Nnansa ni.", "gloss_en": "Three days now."},
        {"turn_id": 3, "speaker": "doctor", "language": "en", "text": "Take paracetamol 1 g every eight hours."},
    ],
    "reference_note": [
        {"id": "s1", "section": "subjective", "text": "Fever for 3 days.", "supported_by": [1, 2]},
        {"id": "s2", "section": "plan", "text": "Paracetamol 1 g every 8 hours.", "supported_by": [3]},
    ],
    "key_facts": [
        {"fact_id": "f01", "type": "symptom", "value": "fever for 3 days", "turn_id": 2},
        {"fact_id": "f02", "type": "dose", "value": "1 g every 8 hours", "turn_id": 3},
    ],
    "traps": ["The doctor never measures the temperature."],
}


def broken(change):
    data = copy.deepcopy(GOOD)
    change(data)
    return check_script(data)


def test_good_script_has_no_problems():
    assert check_script(GOOD) == []


def test_missing_field_is_reported():
    problems = broken(lambda d: d.pop("key_facts"))
    assert problems == ["missing field(s): key_facts"]


def test_not_fictional_is_rejected():
    assert any("fictional" in p for p in broken(lambda d: d.update(fictional=False)))


def test_sentence_pointing_to_missing_turn():
    problems = broken(lambda d: d["reference_note"][1].update(supported_by=[3, 42]))
    assert problems == ["s2: supported_by points to turn(s) that do not exist: [42]"]


def test_sentence_with_no_support():
    assert any("at least one turn_id" in p for p in broken(lambda d: d["reference_note"][0].update(supported_by=[])))


def test_fact_pointing_to_missing_turn():
    assert broken(lambda d: d["key_facts"][0].update(turn_id=7)) == ["f01: turn_id 7 does not exist"]


def test_duplicate_turn_id():
    assert any("used twice" in p for p in broken(lambda d: d["turns"][2].update(turn_id=1)))


def test_text_turn_id_is_rejected():
    # "2" (text) is not 2 (number): a common slip when typing JSON by hand
    assert any("whole number" in p for p in broken(lambda d: d["turns"][1].update(turn_id="2")))


def test_twi_turn_needs_gloss():
    assert any("gloss_en" in p for p in broken(lambda d: d["turns"][1].pop("gloss_en")))


def test_wrong_language_section_type_speaker():
    def change(d):
        d["turns"][0]["language"] = "twi"
        d["turns"][0]["speaker"] = "nurse"
        d["reference_note"][0]["section"] = "history"
        d["key_facts"][0]["type"] = "duration"

    assert len(broken(change)) == 4


def test_empty_text_and_no_traps():
    def change(d):
        d["turns"][0]["text"] = "   "
        d["traps"] = []

    assert len(broken(change)) == 2


# Hand-typed JSON slips: each must be REPORTED, never crash the checker (Opei's review of #17 found the first one).
MALFORMED = {
    "turn is not an object": (lambda d: d["turns"].append("hello"), "turn #4: must be an object"),
    "sentence is not an object": (lambda d: d["reference_note"].append("x"), "sentence #3: must be an object"),
    "fact is not an object": (lambda d: d["key_facts"].append(5), "fact #3: must be an object"),
    "citation is a list": (lambda d: d["reference_note"][0].update(supported_by=[[1]]), "supported_by must hold whole numbers"),
    "fact turn_id is a list": (lambda d: d["key_facts"][0].update(turn_id=[2]), "f01: turn_id must be a whole number"),
    "sentence id is a list": (lambda d: d["reference_note"][0].update(id=["s1"]), "sentence #1: id must be text"),
    "fact id is a list": (lambda d: d["key_facts"][1].update(fact_id=["f02"]), "fact #2: fact_id must be text"),
    "speaker is a list": (lambda d: d["turns"][0].update(speaker=["doctor"]), "speaker must be one of"),
    "language is a list": (lambda d: d["turns"][1].update(language=["tw"]), "language must be one of"),
    "section is a list": (lambda d: d["reference_note"][1].update(section=["plan"]), "section must be one of"),
    "type is a list": (lambda d: d["key_facts"][1].update(type=["dose"]), "type must be one of"),
}


@pytest.mark.parametrize("case", MALFORMED, ids=list(MALFORMED))
def test_malformed_items_are_reported_not_raised(case):
    change, expected = MALFORMED[case]
    problems = broken(change)  # would raise AttributeError/TypeError before the fix
    assert any(expected in p for p in problems), problems


def test_file_name_must_match_id(tmp_path):
    path = tmp_path / "c02.json"
    path.write_text(json.dumps(GOOD), encoding="utf-8")
    _, problems = load_script(path)
    assert problems == ["c02.json: consultation_id 'c99' does not match the file name 'c02'"]


def test_bad_json_is_reported_not_raised(tmp_path):
    path = tmp_path / "c99.json"
    path.write_text('{"consultation_id": "c99",}', encoding="utf-8")
    data, problems = load_script(path)
    assert data is None and "not valid JSON" in problems[0]


def test_missing_file_is_reported(tmp_path):
    data, problems = load_script(tmp_path / "nope.json")
    assert data is None and problems == ["nope.json: file not found"]


def test_main_exit_codes(tmp_path, capsys):
    (tmp_path / "c99.json").write_text(json.dumps(GOOD), encoding="utf-8")
    assert main([str(tmp_path)]) == 0
    bad = copy.deepcopy(GOOD)
    bad["consultation_id"] = "c97"  # does not match its file name, c98
    (tmp_path / "c98.json").write_text(json.dumps(bad), encoding="utf-8")
    assert main([str(tmp_path)]) == 1
    assert main([str(tmp_path / "empty")]) == 1  # no scripts found
    assert "problem" in capsys.readouterr().out


@pytest.mark.parametrize("path", sorted(SCRIPTS_DIR.glob("*.json")), ids=lambda p: p.name)
def test_every_real_script_is_valid(path):
    _, problems = load_script(path)
    assert problems == []

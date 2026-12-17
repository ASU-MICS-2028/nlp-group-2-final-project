"""Tests for evaluation.run_llm_notes (PLAN V3/V4 on real LLM notes). Mini fictional script, hand-checked."""

import json
from pathlib import Path

from evaluation.run_llm_notes import collect, evaluate, report
from evaluation.term_recall import load_terms

TERMS_CSV = Path(__file__).parent / "fixtures" / "mini_terms.csv"
TERMS = load_terms(TERMS_CSV)
SCRIPT = {
    "consultation_id": "c01",
    "turns": [
        {"turn_id": 1, "speaker": "patient", "language": "en", "text": "I have had fever for 3 days."},
        {"turn_id": 2, "speaker": "doctor", "language": "en", "text": "Take paracetamol, four tablets twice a day."},
    ],
    "key_facts": [
        {"fact_id": "f1", "type": "symptom", "value": "fever for 3 days", "turn_id": 1},
        {"fact_id": "f2", "type": "dose", "value": "4 tablets twice daily", "turn_id": 2},
        {"fact_id": "f3", "type": "drug", "value": "paracetamol", "turn_id": 2},
    ],
}
GOOD = [{"id": "s1", "section": "subjective", "text": "Fever for 3 days.", "supported_by": [1]},
        {"id": "s2", "section": "plan", "text": "Paracetamol 4 tablets twice daily.", "supported_by": [2]}]
BAD = GOOD[:1] + [{"id": "s2", "section": "plan", "text": "Paracetamol 8 tablets twice daily.", "supported_by": [2]}]


def _write(folder: Path, name: str, note: list, problems=()):
    folder.joinpath(name).mkdir(parents=True)
    record = {"consultation_id": "c01", "note": note, "problems": list(problems)}
    folder.joinpath(name, "c01_note.json").write_text(json.dumps(record), encoding="utf-8")


def test_clean_and_damaged_notes_are_scored_by_level(tmp_path):
    notes, trans = tmp_path / "notes", tmp_path / "trans"
    trans.mkdir()
    trans.joinpath("c01_wer0.10_seed1.json").write_text(json.dumps({"turns": SCRIPT["turns"]}), encoding="utf-8")
    _write(notes, "clean", GOOD)
    _write(notes, "c01_wer0.10_seed1", BAD)
    items = collect(notes, [trans], {"c01": SCRIPT})
    assert sorted((i["level"], i["seed"]) for i in items) == [(0.0, 0), (0.1, 1)]
    result = evaluate(items, {"c01": SCRIPT}, TERMS, set())
    clean, damaged = result["by_level"][0.0], result["by_level"][0.1]
    assert clean["recall"] == [(3, 3)] and clean["unsupported"] == [(0, 2)]
    # the wrong dose loses f2 and is unsupported; N2 flags it because 8 is not in the cited turn
    assert damaged["recall"] == [(2, 3)] and damaged["unsupported"] == [(1, 2)]
    assert damaged["flagged"] == [(1, 2)]
    assert result["pairs"][("unsupported", "flagged")] == 1
    assert "0.10 | 1 | 0 |" in "\n".join(report(result))


def test_failed_note_is_counted_not_scored(tmp_path):
    notes, trans = tmp_path / "notes", tmp_path / "trans"
    trans.mkdir()
    trans.joinpath("c01_wer0.20_seed2.json").write_text(json.dumps({"turns": SCRIPT["turns"]}), encoding="utf-8")
    _write(notes, "c01_wer0.20_seed2", [], problems=["blocked"])
    result = evaluate(collect(notes, [trans], {"c01": SCRIPT}), {"c01": SCRIPT}, TERMS, set())
    row = result["by_level"][0.2]
    assert (row["n"], row["failed"], row["recall"]) == (1, 1, [])


def test_flat_layout_is_read_like_the_folder_layout(tmp_path):
    notes, trans = tmp_path / "notes", tmp_path / "trans"
    notes.mkdir()
    trans.mkdir()
    trans.joinpath("c01_wer0.10_seed1.json").write_text(json.dumps({"turns": SCRIPT["turns"]}), encoding="utf-8")
    notes.joinpath("c01_wer0.10_seed1.json").write_text(json.dumps({"consultation_id": "c01", "note": GOOD}),
                                                         encoding="utf-8")
    items = collect(notes, [trans], {"c01": SCRIPT})
    assert [(i["level"], i["seed"]) for i in items] == [(0.1, 1)]

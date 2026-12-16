"""Checks on the planted-error set (V4). The scripts themselves are checked by src/notes/scripts.py
(PR #17, tests/test_scripts.py), so their rules live in one place only."""
import json
from pathlib import Path

DIR = Path(__file__).resolve().parents[1] / "data_scripts" / "consultations"


def test_planted_set_has_exactly_one_error_per_note():
    variants = json.loads((DIR / "planted" / "planted_errors.json").read_text(encoding="utf-8"))
    assert len(variants) >= 40
    for v in variants:
        flagged = [s for s in v["note"] if s["expected_flag"]]
        assert len(flagged) == 1 and flagged[0]["id"] == v["changed_sentence"]
        assert flagged[0]["text"] == v["planted_text"] != v["original_text"]


def test_planted_notes_match_their_scripts_apart_from_the_planted_sentence():
    variants = json.loads((DIR / "planted" / "planted_errors.json").read_text(encoding="utf-8"))
    for v in variants:
        script = json.loads((DIR / f"{v['consultation_id']}.json").read_text(encoding="utf-8"))
        reference = {s["id"]: s for s in script["reference_note"]}
        for s in v["note"]:
            if s["expected_flag"]:
                continue
            assert s["id"] in reference, (v["variant_id"], s["id"])
            assert (s["text"], s["supported_by"]) == (reference[s["id"]]["text"], reference[s["id"]]["supported_by"])


def test_invented_sentences_sit_in_their_own_soap_section_in_order():
    # review on PR #6: all 10 used to be appended to "plan", a position a checker could learn instead of the content
    order = {"subjective": 0, "objective": 1, "assessment": 2, "plan": 3}
    variants = json.loads((DIR / "planted" / "planted_errors.json").read_text(encoding="utf-8"))
    inserted = [v for v in variants if v["error_type"] == "unsupported"]
    assert len({next(s["section"] for s in v["note"] if s["expected_flag"]) for v in inserted}) >= 3
    for v in inserted:
        ranks = [order[s["section"]] for s in v["note"]]
        assert ranks == sorted(ranks), v["variant_id"]

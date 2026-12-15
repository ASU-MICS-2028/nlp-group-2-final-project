"""Checks on the consultation scripts (N3) and the planted-error set (V4)."""
import json
from pathlib import Path

import pytest

DIR = Path(__file__).resolve().parents[1] / "data_scripts" / "consultations"
SCRIPTS = sorted(DIR.glob("c*.json"))


@pytest.mark.parametrize("path", SCRIPTS, ids=lambda p: p.stem)
def test_every_reference_points_to_a_real_turn(path):
    d = json.loads(path.read_text(encoding="utf-8"))
    ids = {t["turn_id"] for t in d["turns"]}
    assert d["consultation_id"] == path.stem and d["fictional"] is True
    assert all(set(s["supported_by"]) <= ids for s in d["reference_note"])
    assert all(f["turn_id"] in ids for f in d["key_facts"])
    # every Twi or mixed turn carries an English gloss
    assert all(t.get("gloss_en") for t in d["turns"] if t["language"] != "en")


def test_planted_set_has_exactly_one_error_per_note():
    variants = json.loads((DIR / "planted" / "planted_errors.json").read_text(encoding="utf-8"))
    assert len(variants) >= 40
    for v in variants:
        flagged = [s for s in v["note"] if s["expected_flag"]]
        assert len(flagged) == 1 and flagged[0]["id"] == v["changed_sentence"]
        assert flagged[0]["text"] == v["planted_text"] != v["original_text"]

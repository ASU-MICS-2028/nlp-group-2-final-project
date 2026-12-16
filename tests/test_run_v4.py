"""Tests for the V4 runner (src/evaluation/run_v4.py) on a two-sentence fictional script."""

import json
from pathlib import Path

from evaluation.run_v4 import build, fake_citation, run_setting, score

SCRIPT = {"consultation_id": "c01", "turns": [
    {"turn_id": 1, "speaker": "doctor", "language": "en", "text": "Your temperature is 38.9 degrees."},
    {"turn_id": 2, "speaker": "doctor", "language": "en", "text": "Take paracetamol 1 g every eight hours."}]}
TRUE = [{"id": "s1", "text": "Temperature 38.9 °C.", "supported_by": [1], "expected_flag": False},
        {"id": "s2", "text": "Paracetamol 1 g every 8 hours.", "supported_by": [2], "expected_flag": False}]
PLANTED = [
    {"variant_id": "c01-wrong_finding", "consultation_id": "c01", "error_type": "wrong_finding",
     "note": [dict(TRUE[0], text="Temperature 40.2 °C.", expected_flag=True), TRUE[1]]},
    {"variant_id": "c01-unsupported", "consultation_id": "c01", "error_type": "unsupported",
     "note": TRUE + [{"id": "s_planted", "text": "Paracetamol allergy.", "supported_by": [], "expected_flag": True}]},
]


def test_true_sentences_are_counted_once_and_both_errors_caught():
    pos, neg = run_setting(PLANTED, {"c01": SCRIPT}, tiers="ab", gloss=False, stress=False,
                           drugs=frozenset({"paracetamol"}), min_coverage=0.1)
    r = score(pos, neg, unverifiable_is_flag=False)
    assert (r["tp"], r["fp"], r["fn"], r["tn"]) == (2, 0, 0, 2)   # s1 and s2 counted once, not per variant


def test_tier_a_only_misses_the_wrong_number():
    pos, neg = run_setting(PLANTED, {"c01": SCRIPT}, tiers="a", gloss=False, stress=False,
                           drugs=frozenset(), min_coverage=0.1)
    assert score(pos, neg, False)["by_type"] == {"wrong_finding": (0, 1), "unsupported": (1, 1)}


def test_fake_citation_picks_the_turn_sharing_most_words():
    assert fake_citation({"text": "Paracetamol allergy."}, None, SCRIPT["turns"]) == [2]


def test_build_writes_a_report(tmp_path):
    (tmp_path / "c01.json").write_text(json.dumps(SCRIPT))
    (tmp_path / "planted.json").write_text(json.dumps(PLANTED))
    (tmp_path / "terms.csv").write_text("term,category,source\nparacetamol,drug,test\n")
    text = build(tmp_path, tmp_path / "planted.json", tmp_path / "terms.csv")
    assert "Chosen:" in text and "| a+b | pass |" in text and "## How to report these numbers" in text


def test_evidence_says_how_to_report_the_numbers():
    # review on #14: tier a's score comes from empty citations; the headline is the stress setting; Twi is a fairness result
    text = (Path(__file__).resolve().parents[1] / "evidence" / "v4-grounding-planted.md").read_text(encoding="utf-8")
    section = text.split("## How to report these numbers")[1].split("## Every miss")[0]
    for must in ("Tier a is an artefact", "Headline = the stress setting", "unverifiable = flag", "fairness result"):
        assert must in section

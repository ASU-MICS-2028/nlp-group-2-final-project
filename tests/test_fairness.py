"""Tests for evaluation.fairness (PLAN V2). Hand-made CSVs with known WERs."""

import csv
from pathlib import Path

import pytest

from evaluation.fairness import build, clip_items, groups_of, pool
from evaluation.term_recall import load_terms

TERMS = load_terms(Path(__file__).parent / "fixtures" / "mini_terms.csv")


def write(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["id", "reference", "hypothesis", "accent"])
        writer.writerows(rows)
    return path


@pytest.fixture
def runs(tmp_path):
    # twi clips: 1 error in 4 words (0.25); zulu clips: 2 errors in 4 words (0.50); 5 clips each
    base = [(f"t{i}", "take amlodipine every day", "take amlodipine every night", "Twi") for i in range(5)]
    base += [(f"z{i}", "take amlodipine every day", "take am lot every day", "zulu") for i in range(5)]
    better = [(i, ref, ref, acc) for i, ref, _, acc in base]  # a perfect system on the same clips
    return write(tmp_path / "a.csv", base), write(tmp_path / "b.csv", better)


def test_clip_items_hand_example():
    # "the patient has fever" -> "the patient had a fever": S1 I1 over 4 words; 1 drug said? none -> (0, 0)
    items = clip_items([{"reference": "the patient has fever", "hypothesis": "the patient had a fever"}], TERMS)
    assert items["wer"] == [(2, 4)]
    assert items["drug"] == [(0, 0)]


def test_groups_are_lower_cased():
    rows = [{"accent": "Twi"}, {"accent": "twi "}, {"accent": ""}]
    assert groups_of(rows, "accent") == {"twi": [0, 1], "unknown": [2]}
    with pytest.raises(ValueError):
        groups_of(rows, "domain")


def test_table_gap_heldout_and_paired(runs):
    a, b = runs
    text = build([f"zero-shot={a}", f"lora={b}"], "accent", {"zulu"}, TERMS, ["a.csv", "b.csv"])
    assert "zulu (held out) | 5 | - | 20 | 0.5000 [0.5000, 0.5000]" in text
    assert "twi | 5 | - | 20 | 0.2500 [0.2500, 0.2500]" in text
    assert "zulu 0.5000 - twi 0.2500 = 0.2500 [0.2500, 0.2500]" in text
    assert "Seen accents WER 0.2500 [0.2500, 0.2500]; held-out accents WER 0.5000 [0.5000, 0.5000]" in text
    # drug recall: twi keeps amlodipine (5/5), zulu loses it (0/5)
    assert "| 1.0000 [1.0000, 1.0000]" in text and "| 0.0000 [0.0000, 0.0000]" in text
    # paired: lora is perfect, so the difference is -0.375 overall; every resample mixes twi (-0.25) and zulu
    # (-0.50) clips, so the interval must lie inside [-0.50, -0.25], and 0 is never reached (p = 0)
    (line,) = [x for x in text.splitlines() if x.startswith("ALL | 10 | 0.3750 | 0.0000 | -0.3750 [")]
    low, high = (float(v) for v in line.split("[")[1].split("]")[0].split(","))
    assert -0.5 <= low <= high <= -0.25
    assert line.endswith("| 0.000 | yes")


def test_small_groups_are_marked_and_left_out_of_the_gap(tmp_path):
    path = write(tmp_path / "s.csv", [("a", "fever", "fever", "twi"), ("b", "cough", "cold", "zulu")])
    text = build([f"x={path}"], "accent", set(), None, ["s.csv"])
    assert "(< 5 clips)" in text and "not computed" in text


def test_unknown_heldout_and_different_clips_raise(runs, tmp_path):
    a, _ = runs
    with pytest.raises(ValueError):
        build([f"x={a}"], "accent", {"hausa"}, None, ["a.csv"])
    other = write(tmp_path / "o.csv", [("q", "fever", "fever", "twi")])
    with pytest.raises(ValueError):
        build([f"x={a}", f"y={other}"], "accent", set(), None, ["a", "o"])


def test_pool_sums_clips_per_speaker():
    # speaker A: (1/4) and (3/4) -> one item (4, 8); speaker B: (0/4) -> (0, 4)
    items = [(1, 4), (3, 4), (0, 4)]
    assert sorted(pool(items, [0, 1, 2], ["A", "A", "B"])) == [(0, 4), (4, 8)]
    assert pool(items, [0, 2], None) == [(1, 4), (0, 4)]


def test_speaker_file_regroups_and_counts_speakers(runs, tmp_path):
    a, b = runs
    spk = tmp_path / "spk.csv"
    with open(spk, "w", newline="", encoding="utf-8") as handle:
        w = csv.writer(handle)
        w.writerow(["id", "speaker_id", "group"])
        w.writerows([(f"t{i}", f"s{i % 2}", "ghana") for i in range(5)] + [(f"z{i}", "s9", "held-out") for i in range(5)])
    text = build([f"zero-shot={a}", f"lora={b}"], "group", {"held-out"}, None, ["a.csv", "b.csv"], spk)
    assert "Bootstrap items are SPEAKERS" in text
    assert "ghana | 5 | 2 | 20 | 0.2500" in text
    assert "held-out (held out) | 5 | 1 | 20 | 0.5000 [1 item]" in text

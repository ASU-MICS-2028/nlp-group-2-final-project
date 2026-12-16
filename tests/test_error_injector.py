"""Tests for evaluation.error_injector (PLAN V3, X3). Hand-worked counts in the comments."""

import random
from pathlib import Path

import pytest

from evaluation.error_injector import (
    change_number,
    inject,
    mix_from_csv,
    near_miss,
    split_errors,
)
from evaluation.wer import words

TURNS = [
    "Good morning. What brings you here today?",
    "I have had fever and headache for three days, and I vomited yesterday.",
    "Your temperature is 38.9 degrees. The malaria test is positive.",
    "Take artemether-lumefantrine, four tablets twice a day for three days.",
    "Take paracetamol 1 g every eight hours for the fever.",
    "Drink plenty of water and come back if you vomit everything or feel worse.",
]
N = len([w for t in TURNS for w in words(t)])


def test_split_errors_worked_examples():
    # 5 errors, 60/20/20 -> 3, 1, 1 exactly
    assert split_errors(5, (0.6, 0.2, 0.2)) == (3, 1, 1)
    # 7 errors -> 4.2, 1.4, 1.4 -> floors 4, 1, 1 (6); the one left goes to the largest remainder, D (tie, first) -> 4, 2, 1
    assert split_errors(7, (0.6, 0.2, 0.2)) == (4, 2, 1)
    with pytest.raises(ValueError):
        split_errors(5, (0.5, 0.5, 0.5))


def test_changed_numbers_are_different_numbers():
    rng = random.Random(0)
    for token in ["1", "8", "38", "500"]:
        for _ in range(20):
            new = change_number(token, rng)
            assert new != token and new.isdigit() and not new.startswith("0")


def test_near_miss_changes_one_letter():
    rng = random.Random(0)
    new = near_miss("laxative", rng)
    assert new != "laxative" and len(new) == len("laxative")
    assert sum(a != b for a, b in zip(new, "laxative")) == 1


def test_zero_wer_gives_the_gold_text_unchanged():
    result = inject(TURNS, 0.0, seed=1)
    assert result.turns == TURNS  # case and punctuation kept: real ASR output has them too
    assert result.measured_wer == 0.0


def test_decimal_survives_at_level_zero_and_counts_as_one_error_when_hit():
    # review on PR #10: "38.9" must reach the note generator as one number, not "38 9"
    assert "38.9" in inject(TURNS, 0.0, seed=1).turns[2]
    for seed in range(50):
        result = inject(TURNS, 0.3, seed=seed)
        token = next(w for w in result.turns[2].split() if w[:1].isdigit())
        assert token.count(".") == 1  # never split, never deleted
        assert abs(result.measured_wer - 0.3) <= 0.02


def test_sentence_ends_are_kept_for_the_note_generator():
    result = inject(TURNS, 0.2, seed=3)
    assert sum(t.count(".") + t.count("?") for t in result.turns) >= 6


@pytest.mark.parametrize("target", [0.05, 0.1, 0.2, 0.3, 0.4])
@pytest.mark.parametrize("seed", [1, 2, 3])
def test_measured_wer_is_within_two_points(target, seed):
    result = inject(TURNS, target, seed=seed)
    assert abs(result.measured_wer - target) <= 0.02
    assert len(result.turns) == len(TURNS)  # turn structure kept for the note generator


def test_same_seed_same_damage_other_seed_other_damage():
    assert inject(TURNS, 0.2, seed=7).turns == inject(TURNS, 0.2, seed=7).turns
    assert inject(TURNS, 0.2, seed=7).turns != inject(TURNS, 0.2, seed=8).turns


def test_drug_words_are_hit_more_often_when_weighted():
    drugs = {"artemether", "lumefantrine", "paracetamol"}

    def drug_hit_rate(weight):
        hits = 0
        for seed in range(200):
            result = inject(TURNS, 0.1, seed=seed, drug_words=drugs, drug_weight=weight)
            text = words(" ".join(result.turns))
            hits += sum(1 for d in drugs if d not in text)
        return hits / (200 * len(drugs))

    assert drug_hit_rate(3.0) > 1.5 * drug_hit_rate(1.0)


def test_bad_inputs_raise():
    with pytest.raises(ValueError):
        inject(["", "  "], 0.1, seed=1)
    with pytest.raises(ValueError):
        inject(TURNS, 1.5, seed=1)


def test_mix_from_csv_ignores_spoken_punctuation(tmp_path):
    # "take two tablets daily" -> "take tablets daily now full stop": "two" deleted (D), "now" inserted (I),
    # "full" and "stop" are dictated punctuation and are left out -> S 0, D 1, I 1 -> mix (0, 0.5, 0.5)
    path = tmp_path / "t.csv"
    path.write_text("id,reference,hypothesis\na,take two tablets daily,take tablets daily now full stop\n", encoding="utf-8")
    assert mix_from_csv(path) == (0.0, 0.5, 0.5)


def test_mix_measured_on_e2_and_e3_matches_the_evidence():
    """The X3 headline mix (evidence/x3-fact-survival-measured-mix.txt) comes from our own E2/E3 transcripts."""
    root = Path(__file__).resolve().parents[1] / "evidence"
    s, d, i = mix_from_csv(root / "e2-whisper-small-zeroshot.csv")
    assert (round(s, 3), round(d, 3), round(i, 3)) == (0.591, 0.072, 0.337)
    s, d, i = mix_from_csv(root / "e3-whisper-small-lora.csv")
    assert (round(s, 3), round(d, 3), round(i, 3)) == (0.591, 0.099, 0.310)

"""Tests for evaluation.cer (PLAN V1, ADR-6). Every expected number is worked out by hand in the comment."""

import random

import pytest

from evaluation.cer import cer, characters, corpus_cer, count_char_errors


def test_worked_example_from_docstring():
    # f e v e r -> f i v e r: e->i is 1 S, N = 5 -> 1 / 5 = 0.2
    c = count_char_errors("fever", "fiver")
    assert (c.substitutions, c.deletions, c.insertions, c.ref_words) == (1, 0, 0, 5)
    assert c.wer == pytest.approx(0.2)


def test_space_between_words_counts():
    # "no cough" has 8 characters (n o _ c o u g h); "nocough" lost the space: 1 D -> 1 / 8
    assert cer("no cough", "nocough") == pytest.approx(1 / 8)


def test_same_normalisation_as_wer():
    # case and punctuation are removed first, so these are identical
    assert cer("Fever, headache.", "fever headache") == 0.0
    assert characters("Ab, c!") == ["a", "b", " ", "c"]


def test_twi_letters_are_different_characters():
    # "yɛ" vs "ye": ɛ->e is 1 S, N = 2 -> 0.5. ADR-6 keeps ɛ and ɔ as their own letters.
    assert cer("yɛ", "ye") == pytest.approx(0.5)


def test_empty_hypothesis_is_all_deletions():
    assert cer("fever", "") == pytest.approx(1.0)


def test_empty_reference_raises():
    with pytest.raises(ValueError):
        cer("", "fever")


def test_corpus_cer_adds_before_dividing():
    # (fever, fiver): 1 error / 5 chars; (ab, ab): 0 / 2 -> 1 / 7, not the mean of 0.2 and 0
    total = corpus_cer([("fever", "fiver"), ("ab", "ab")])
    assert total.wer == pytest.approx(1 / 7)


def test_matches_jiwer_on_random_pairs():
    jiwer = pytest.importorskip("jiwer")
    rng = random.Random(7)
    vocab = ["fever", "cough", "mg", "amlodipine", "yɛ", "me", "ho", "a"]
    for _ in range(300):
        ref = " ".join(rng.choice(vocab) for _ in range(rng.randint(1, 6)))
        hyp = " ".join(rng.choice(vocab) for _ in range(rng.randint(0, 6)))
        if not hyp:
            continue  # jiwer refuses an empty hypothesis string; our empty case is tested above
        assert cer(ref, hyp) == pytest.approx(jiwer.cer(ref, hyp))

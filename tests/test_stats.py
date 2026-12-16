"""Tests for evaluation.stats (PLAN V1). Hand-worked where possible; seeded where random."""

import pytest

from evaluation.stats import bootstrap_ci, group_gap, paired_bootstrap, percentile, ratio


def test_ratio_worked_example():
    # A = (1, 4), B = (0, 5), C = (3, 3) -> 4 / 12
    assert ratio([(1, 4), (0, 5), (3, 3)]) == pytest.approx(1 / 3)
    with pytest.raises(ValueError):
        ratio([(1, 0)])


def test_percentile_interpolates_like_numpy():
    values = [1.0, 2.0, 3.0, 4.0]
    assert percentile(values, 0) == 1.0
    assert percentile(values, 50) == 2.5
    assert percentile(values, 100) == 4.0


def test_bootstrap_is_seeded_and_brackets_the_estimate():
    items = [(1, 4), (0, 5), (3, 3), (2, 10), (0, 7)]
    a = bootstrap_ci(items, n_resamples=500, seed=1)
    b = bootstrap_ci(items, n_resamples=500, seed=1)
    assert (a.low, a.high) == (b.low, b.high)
    assert a.low <= a.estimate <= a.high
    assert a.estimate == pytest.approx(6 / 29)


def test_identical_items_give_a_zero_width_interval():
    ci = bootstrap_ci([(1, 4)] * 10, n_resamples=200)
    assert ci.low == ci.high == pytest.approx(0.25)


def test_bootstrap_needs_two_items():
    with pytest.raises(ValueError):
        bootstrap_ci([(1, 4)])


def test_paired_same_system_is_not_significant():
    items = [(1, 4), (0, 5), (3, 3), (2, 10)]
    r = paired_bootstrap(items, items, n_resamples=300)
    assert r.difference == 0 and r.low == 0 and r.high == 0
    assert r.p_value == 1.0 and not r.significant


def test_paired_clear_improvement_is_significant():
    # B makes 1 error per 10 words on every clip, A makes 5: B - A = -0.4 on every resample
    a = [(5, 10)] * 20
    b = [(1, 10)] * 20
    r = paired_bootstrap(a, b, n_resamples=300)
    assert r.difference == pytest.approx(-0.4)
    assert r.significant and r.p_value == 0.0
    with pytest.raises(ValueError):
        paired_bootstrap(a, b[:5])


def test_group_gap_error_rate_and_recall():
    groups = {"ghana": [(1, 10)] * 5, "nigeria": [(3, 10)] * 5, "kenya": [(5, 10)] * 5}
    g = group_gap(groups, n_resamples=200)
    assert (g.best_group, g.worst_group) == ("ghana", "kenya")
    assert g.gap == pytest.approx(0.4) and g.low == pytest.approx(0.4)
    r = group_gap(groups, lower_is_better=False, n_resamples=200)  # treat the scores as recall
    assert (r.best_group, r.worst_group) == ("kenya", "ghana")
    assert r.gap == pytest.approx(0.4)


def test_group_gap_resamples_the_choice_of_best_and_worst():
    # 6 groups with the SAME true error rate; any observed gap is luck. If the pair were fixed, the resampled gap
    # could go negative or near 0; picking best and worst again in each resample keeps every resampled gap >= 0.
    rng = __import__("random").Random(0)
    groups = {f"g{k}": [(rng.randint(0, 4), 10) for _ in range(4)] for k in range(6)}
    g = group_gap(groups, n_resamples=300)
    assert g.low >= 0
    assert 0 <= g.same_pair_share < 0.5  # with equal groups the "best" and "worst" change between resamples
    clear = {"a": [(1, 10)] * 5, "b": [(5, 10)] * 5}
    assert group_gap(clear, n_resamples=100).same_pair_share == 1.0


def test_all_zero_denominators_give_a_clear_error():
    zero = [(0, 0), (0, 0)]
    with pytest.raises(ValueError, match="denominator"):
        paired_bootstrap(zero, zero, n_resamples=10)
    with pytest.raises(ValueError, match="denominator"):
        group_gap({"a": zero, "b": zero}, n_resamples=10)

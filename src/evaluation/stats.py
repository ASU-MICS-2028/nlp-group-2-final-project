"""Bootstrap confidence intervals, paired bootstrap tests and group gaps (PLAN task V1; used in X1 to X7).

In one sentence: the bootstrap re-draws our test items many times, with replacement, to see how much a score would
move if we had drawn a different test set of the same size.

Why here: our test sets are small (10 scripts, a few hundred clips). "WER 0.31 vs 0.28" means nothing until we know
whether that gap is bigger than the wobble from which clips happened to be picked.

Every score we report is a RATIO OF SUMS: corpus WER = total errors / total reference words, fact recall = facts found
/ facts in the scripts. So each item is a pair (numerator, denominator), e.g. one clip = (errors, reference words),
and a resample keeps the same ratio-of-sums rule. Percentile interval: Efron and Tibshirani (1993), An Introduction
to the Bootstrap, chapter "Confidence intervals based on bootstrap percentiles".

Worked example, 3 clips as (errors, words): A = (1, 4), B = (0, 5), C = (3, 3)
  score of the real set           = (1 + 0 + 3) / (4 + 5 + 3) = 4 / 12 = 0.333
  one resample, say A, C, C       = (1 + 3 + 3) / (4 + 3 + 3) = 7 / 10 = 0.700
  repeat n_resamples times; the 95% interval is the 2.5th and 97.5th percentile of the resampled scores.

Paired test (Koehn 2004, "Statistical significance tests for machine translation evaluation", EMNLP): systems A and B
are scored on the SAME items. Each resample draws item indices once and scores BOTH systems on them, so the
difference only reflects the systems, not which items were drawn. Our p-value (a simple two-sided version, not
Koehn's exact counting) = 2 x the share of resamples where the difference has the opposite sign to the real one (or
is 0), capped at 1. We call a difference significant only when its 95% interval excludes 0.

All randomness goes through random.Random(seed): same seed, same numbers.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

Item = tuple[float, float]  # (numerator, denominator)

DEFAULT_RESAMPLES = 2000
DEFAULT_SEED = 42


def ratio(items: list[Item]) -> float:
    """Ratio of sums. Raises ValueError if the denominators add up to zero."""
    den = sum(d for _, d in items)
    if den == 0:
        raise ValueError("the denominators add up to 0, the score is undefined")
    return sum(n for n, _ in items) / den


def percentile(sorted_values: list[float], q: float) -> float:
    """Percentile with linear interpolation (same as numpy's default), q in [0, 100]."""
    if not sorted_values:
        raise ValueError("no values")
    pos = (len(sorted_values) - 1) * q / 100
    low, high = math.floor(pos), math.ceil(pos)
    return sorted_values[low] + (sorted_values[high] - sorted_values[low]) * (pos - low)


@dataclass
class Interval:
    estimate: float
    low: float
    high: float
    n_items: int
    n_resamples: int
    seed: int

    def __str__(self) -> str:
        return f"{self.estimate:.4f} [{self.low:.4f}, {self.high:.4f}]"


def _resampled_ratios(items: list[Item], rng: random.Random, n_resamples: int) -> list[float]:
    n = len(items)
    values = []
    for _ in range(n_resamples):
        draw = [items[rng.randrange(n)] for _ in range(n)]
        den = sum(d for _, d in draw)
        if den == 0:
            continue  # a resample with no reference words has no score; skip it
        values.append(sum(num for num, _ in draw) / den)
    if not values:
        raise ValueError("every resample had a zero denominator")
    return sorted(values)


def bootstrap_ci(
    items: list[Item], n_resamples: int = DEFAULT_RESAMPLES, seed: int = DEFAULT_SEED, level: float = 95.0
) -> Interval:
    """Percentile bootstrap interval for a ratio-of-sums score over items."""
    if len(items) < 2:
        raise ValueError("need at least 2 items to bootstrap")
    values = _resampled_ratios(items, random.Random(seed), n_resamples)
    tail = (100 - level) / 2
    return Interval(ratio(items), percentile(values, tail), percentile(values, 100 - tail), len(items), n_resamples, seed)


@dataclass
class PairedResult:
    a: float
    b: float
    difference: float  # b - a
    low: float
    high: float
    p_value: float
    n_items: int
    n_resamples: int
    seed: int

    @property
    def significant(self) -> bool:
        """True when the 95% interval of the difference does not include 0."""
        return self.low > 0 or self.high < 0


def paired_bootstrap(
    items_a: list[Item],
    items_b: list[Item],
    n_resamples: int = DEFAULT_RESAMPLES,
    seed: int = DEFAULT_SEED,
    level: float = 95.0,
) -> PairedResult:
    """Is system B's score different from system A's on the same items? Items must be in the same order."""
    if len(items_a) != len(items_b):
        raise ValueError(f"paired test needs the same items: {len(items_a)} vs {len(items_b)}")
    if len(items_a) < 2:
        raise ValueError("need at least 2 items to bootstrap")
    rng = random.Random(seed)
    n = len(items_a)
    diffs = []
    for _ in range(n_resamples):
        idx = [rng.randrange(n) for _ in range(n)]
        den_a = sum(items_a[i][1] for i in idx)
        den_b = sum(items_b[i][1] for i in idx)
        if den_a == 0 or den_b == 0:
            continue
        diffs.append(sum(items_b[i][0] for i in idx) / den_b - sum(items_a[i][0] for i in idx) / den_a)
    if not diffs:
        raise ValueError("every resample had a zero denominator")
    diffs.sort()
    a, b = ratio(items_a), ratio(items_b)
    observed = b - a
    if observed >= 0:
        flipped = sum(1 for d in diffs if d <= 0)
    else:
        flipped = sum(1 for d in diffs if d >= 0)
    p = min(1.0, 2 * flipped / len(diffs))
    tail = (100 - level) / 2
    return PairedResult(
        a, b, observed, percentile(diffs, tail), percentile(diffs, 100 - tail), p, n, n_resamples, seed
    )


@dataclass
class GapResult:
    best_group: str
    worst_group: str
    best: float
    worst: float
    gap: float  # how much worse the worst group is: worst - best for error rates, best - worst for recall
    low: float
    high: float
    n_resamples: int
    seed: int
    same_pair_share: float = 1.0  # share of resamples that chose the same best and worst groups


def group_gap(
    groups: dict[str, list[Item]],
    lower_is_better: bool = True,
    n_resamples: int = DEFAULT_RESAMPLES,
    seed: int = DEFAULT_SEED,
    level: float = 95.0,
) -> GapResult:
    """Best-to-worst gap between groups (e.g. accents), with a bootstrap interval.

    Winner's curse: picking the best and the worst group on the same data we measure them on pushes the observed gap
    UP, most of all with small groups (a small group is more often extreme just by chance). So the interval does NOT
    fix the best and worst groups: each resample redraws the items inside EVERY group separately (the groups are
    independent sets of speakers), then picks that resample's best and worst groups again and records their gap.
    The estimate is still the gap on the real data; report it with this interval and the note that it leans high.
    `same_pair_share` = share of resamples that picked the same best and worst groups as the real data (low = the
    ranking itself is unstable). Changed after review on PR #9 (Nana, 2026-12-16): the first version fixed the pair.
    """
    if len(groups) < 2:
        raise ValueError("need at least 2 groups")
    scores = {name: ratio(items) for name, items in groups.items()}
    ordered = sorted(scores, key=scores.get, reverse=not lower_is_better)
    best, worst = ordered[0], ordered[-1]
    rng = random.Random(seed)
    gaps = []
    same = 0
    for _ in range(n_resamples):
        sampled = {}
        for name in sorted(groups):
            items = groups[name]
            draw = [items[rng.randrange(len(items))] for _ in range(len(items))]
            den = sum(d for _, d in draw)
            if den:
                sampled[name] = sum(n for n, _ in draw) / den
        if len(sampled) < len(groups):
            continue  # a group with no reference words in this resample has no score; skip the resample
        r_order = sorted(sampled, key=sampled.get, reverse=not lower_is_better)
        same += (r_order[0], r_order[-1]) == (best, worst)
        gaps.append(abs(sampled[r_order[-1]] - sampled[r_order[0]]))
    if not gaps:
        raise ValueError("every resample had a zero denominator")
    gaps.sort()
    tail = (100 - level) / 2
    return GapResult(
        best, worst, scores[best], scores[worst],
        (scores[worst] - scores[best]) if lower_is_better else (scores[best] - scores[worst]),
        percentile(gaps, tail), percentile(gaps, 100 - tail), n_resamples, seed, same / len(gaps),
    )

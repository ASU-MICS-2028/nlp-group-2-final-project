"""V2 fairness table: WER per accent group with 95% intervals, the best-to-worst gap, held-out vs seen accents, and a
paired test between two runs (PLAN V2; experiments X1 and X2 in docs/sprint-plan.md).

In one sentence: it answers "does our ASR work equally well for every accent, and did fine-tuning help every accent
or only some?" with numbers that carry their own uncertainty.

Why here: RQ2 (fairness). A single corpus WER hides that one accent can be twice as bad as another, and a small
group's WER wobbles a lot, so every number gets a bootstrap interval (evaluation.stats).

Input: transcripts CSVs from evaluation.run_eval / models.transcribe (id, reference, hypothesis, accent, ...), one per
system, all on the SAME clips (checked, as in evaluation.report). Example:

  python -m evaluation.fairness \
      --run zero-shot=evidence/e2-whisper-small.csv --run lora=evidence/e3-whisper-small-lora.csv \
      --heldout zulu,hausa --terms src/evaluation/medical_terms.csv --out evidence/v2-fairness.md

Items for the bootstrap are clips: (errors, reference words) for WER, (character errors, reference characters) for
CER, (drug terms heard, drug terms said) for drug recall. Groups with fewer than MIN_CLIPS clips are shown but marked
and left out of the gap, because their WER says little.
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path

from evaluation.cer import count_char_errors
from evaluation.report import MIN_CLIPS, load_runs
from evaluation.stats import Item, bootstrap_ci, group_gap, paired_bootstrap
from evaluation.term_recall import TermList, load_terms, term_recall
from evaluation.wer import count_errors

N_RESAMPLES = 2000
SEED = 42


def clip_items(rows: list[dict[str, str]], terms: TermList | None = None) -> dict[str, list[Item]]:
    """Per clip: WER item, CER item and (if a term list is given) drug-recall item, in row order."""
    items: dict[str, list[Item]] = {"wer": [], "cer": [], "drug": []}
    for row in rows:
        w = count_errors(row["reference"], row["hypothesis"])
        c = count_char_errors(row["reference"], row["hypothesis"])
        items["wer"].append((w.errors, w.ref_words))
        items["cer"].append((c.errors, c.ref_words))
        if terms is not None:
            r = term_recall(row["reference"], row["hypothesis"], terms, category="drug")
            items["drug"].append((r.hits, r.total))
    return items


def groups_of(rows: list[dict[str, str]], column: str) -> dict[str, list[int]]:
    """Row indices per value of `column` (e.g. accent). Missing values become "unknown"."""
    groups: dict[str, list[int]] = defaultdict(list)
    for i, row in enumerate(rows):
        if column not in row:
            raise ValueError(f"no column {column!r} to group by")
        groups[(row[column] or "unknown").strip().lower()].append(i)
    return dict(sorted(groups.items()))


def _ci(items: list[Item]) -> str:
    if sum(d for _, d in items) == 0:
        return "n/a"
    if len(items) < 2:
        return f"{sum(n for n, _ in items) / sum(d for _, d in items):.4f} [1 clip]"
    return str(bootstrap_ci(items, n_resamples=N_RESAMPLES, seed=SEED))


def group_table(label: str, rows, items, groups, heldout: set[str], with_drugs: bool) -> list[str]:
    head = "group | clips | ref words | WER [95% CI] | CER [95% CI]" + (" | drug recall [95% CI]" if with_drugs else "")
    lines = [f"### {label}", "", head, "|".join(["---"] * (5 + with_drugs))]
    for name, idx in groups.items():
        mark = (" (held out)" if name in heldout else "") + (f" (< {MIN_CLIPS} clips)" if len(idx) < MIN_CLIPS else "")
        pick = lambda key: [items[key][i] for i in idx]  # noqa: E731
        cells = [f"{name}{mark}", str(len(idx)), str(int(sum(d for _, d in pick("wer")))), _ci(pick("wer")),
                 _ci(pick("cer"))]
        if with_drugs:
            cells.append(_ci(pick("drug")))
        lines.append(" | ".join(cells))
    all_idx = range(len(rows))
    total = ["ALL", str(len(rows)), str(int(sum(d for _, d in items["wer"]))), _ci(items["wer"]), _ci(items["cer"])]
    if with_drugs:
        total.append(_ci([items["drug"][i] for i in all_idx]))
    lines.append(" | ".join(total))
    return lines


def gap_line(items, groups) -> str:
    big = {name: [items["wer"][i] for i in idx] for name, idx in groups.items() if len(idx) >= MIN_CLIPS}
    if len(big) < 2:
        return f"Best-to-worst gap: not computed (fewer than 2 groups with {MIN_CLIPS}+ clips)."
    g = group_gap(big, n_resamples=N_RESAMPLES, seed=SEED)
    return (f"Best-to-worst WER gap (groups with {MIN_CLIPS}+ clips): {g.worst_group} {g.worst:.4f} - "
            f"{g.best_group} {g.best:.4f} = {g.gap:.4f} [{g.low:.4f}, {g.high:.4f}]. The same two groups came out best "
            f"and worst in {g.same_pair_share:.0%} of resamples. The gap leans high (best and worst are picked on the "
            f"same data), so read it with the interval.")


def heldout_line(items, groups, heldout: set[str]) -> str:
    if not heldout:
        return ""
    unknown = heldout - set(groups)
    if unknown:
        raise ValueError(f"held-out group(s) not in the data: {sorted(unknown)}")
    held = [items["wer"][i] for name, idx in groups.items() if name in heldout for i in idx]
    seen = [items["wer"][i] for name, idx in groups.items() if name not in heldout for i in idx]
    return f"Seen accents WER {_ci(seen)}; held-out accents WER {_ci(held)}"


def paired_lines(labels: list[str], all_items, groups) -> list[str]:
    a, b = labels
    lines = [f"### Paired test: {b} vs {a} (same clips; negative difference = {b} has lower WER)", "",
             f"group | clips | WER {a} | WER {b} | difference [95% CI] | p | significant", "---|---|---|---|---|---|---"]
    sets = {"ALL": list(range(len(all_items[a]["wer"])))} | groups
    for name, idx in sets.items():
        if len(idx) < 2:
            continue
        r = paired_bootstrap([all_items[a]["wer"][i] for i in idx], [all_items[b]["wer"][i] for i in idx],
                             n_resamples=N_RESAMPLES, seed=SEED)
        lines.append(f"{name} | {len(idx)} | {r.a:.4f} | {r.b:.4f} | {r.difference:+.4f} [{r.low:+.4f}, {r.high:+.4f}] | "
                     f"{r.p_value:.3f} | {'yes' if r.significant else 'no'}")
    return lines


def build(run_specs: list[str], by: str, heldout: set[str], terms: TermList | None, sources: list[str]) -> str:
    runs = load_runs(run_specs)
    first = next(iter(runs.values()))
    groups = groups_of(first, by)
    all_items = {label: clip_items(rows, terms) for label, rows in runs.items()}
    out = ["# V2 fairness table", "",
           f"Inputs: {', '.join(sources)}. Grouped by `{by}`. Bootstrap: {N_RESAMPLES} resamples, seed {SEED}. "
           "WER/CER use ADR-6 normalisation (numbers not converted).", ""]
    for label, rows in runs.items():
        items = all_items[label]
        out += group_table(label, rows, items, groups, heldout, terms is not None)
        out += ["", gap_line(items, groups)]
        line = heldout_line(items, groups, heldout)
        if line:
            out += ["", line]
        out.append("")
    if len(runs) == 2:
        out += paired_lines(list(runs), all_items, groups)
    elif len(runs) > 2:
        out.append("(Paired tests need exactly 2 runs; run again with the pair you want to compare.)")
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="V2: per-accent WER with confidence intervals and gaps.")
    parser.add_argument("--run", action="append", default=[], help="LABEL=path.csv (give 1 or 2)")
    parser.add_argument("--by", default="accent")
    parser.add_argument("--heldout", default="", help="comma-separated group names never used in training")
    parser.add_argument("--terms", type=Path, help="medical_terms.csv, adds drug recall")
    parser.add_argument("--out", type=Path, help="write the Markdown here instead of printing it")
    args = parser.parse_args(argv)
    heldout = {h.strip().lower() for h in args.heldout.split(",") if h.strip()}
    terms = load_terms(args.terms) if args.terms else None
    sources = [f"{spec.partition('=')[0]}={Path(spec.partition('=')[2]).name}" for spec in args.run]
    text = build(args.run, args.by, heldout, terms, sources)
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        print(text, end="")


if __name__ == "__main__":
    main()

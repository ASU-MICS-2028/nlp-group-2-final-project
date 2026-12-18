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

Items for the bootstrap are clips, or speakers when --speakers is given (all clips of one speaker are summed into one
item and re-drawn together, because clips of the same voice are not independent): (errors, reference words) for WER, (character errors, reference characters) for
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


def pool(items: list[Item], idx, speaker_of: list[str] | None) -> list[Item]:
    """The items at `idx`, summed per speaker when speaker_of is given (cluster bootstrap), else one per clip."""
    if speaker_of is None:
        return [items[i] for i in idx]
    sums: dict[str, list[float]] = {}
    for i in idx:
        n, d = items[i]
        s = sums.setdefault(speaker_of[i], [0.0, 0.0])
        s[0] += n
        s[1] += d
    return [(n, d) for n, d in sums.values()]


def load_speakers(path: Path, rows: list[dict[str, str]]) -> tuple[list[str], list[str]]:
    """Speaker id and E1 group for every row, from a CSV with columns id, speaker_id, group."""
    import csv
    with open(path, newline="", encoding="utf-8") as handle:
        table = {r["id"]: r for r in csv.DictReader(handle)}
    missing = [r["id"] for r in rows if r["id"] not in table]
    if missing:
        raise ValueError(f"{len(missing)} clip(s) have no speaker in {path}, e.g. {missing[0]}")
    return [table[r["id"]]["speaker_id"] for r in rows], [table[r["id"]]["group"] for r in rows]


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
        return f"{sum(n for n, _ in items) / sum(d for _, d in items):.4f} [1 item]"
    return str(bootstrap_ci(items, n_resamples=N_RESAMPLES, seed=SEED))


def group_table(label: str, rows, items, groups, heldout: set[str], with_drugs: bool,
                speaker_of: list[str] | None = None) -> list[str]:
    head = ("group | clips | speakers | ref words | WER [95% CI] | CER [95% CI]"
            + (" | drug recall [95% CI]" if with_drugs else ""))
    lines = [f"### {label}", "", head, "|".join(["---"] * (6 + with_drugs))]
    for name, idx in groups.items():
        mark = (" (held out)" if name in heldout else "") + (f" (< {MIN_CLIPS} clips)" if len(idx) < MIN_CLIPS else "")
        pick = lambda key: pool(items[key], idx, speaker_of)  # noqa: E731
        n_spk = len({speaker_of[i] for i in idx}) if speaker_of else "-"
        cells = [f"{name}{mark}", str(len(idx)), str(n_spk), str(int(sum(d for _, d in pick("wer")))),
                 _ci(pick("wer")), _ci(pick("cer"))]
        if with_drugs:
            cells.append(_ci(pick("drug")))
        lines.append(" | ".join(cells))
    all_idx = range(len(rows))
    n_all = len(set(speaker_of)) if speaker_of else "-"
    total = ["ALL", str(len(rows)), str(n_all), str(int(sum(d for _, d in items["wer"]))),
             _ci(pool(items["wer"], all_idx, speaker_of)), _ci(pool(items["cer"], all_idx, speaker_of))]
    if with_drugs:
        total.append(_ci(pool(items["drug"], all_idx, speaker_of)))
    lines.append(" | ".join(total))
    return lines


def gap_line(items, groups, speaker_of: list[str] | None = None) -> str:
    big = {name: pool(items["wer"], idx, speaker_of) for name, idx in groups.items() if len(idx) >= MIN_CLIPS}
    big = {name: its for name, its in big.items() if len(its) >= 2}  # one speaker cannot be bootstrapped
    if len(big) < 2:
        return f"Best-to-worst gap: not computed (fewer than 2 groups with {MIN_CLIPS}+ clips)."
    g = group_gap(big, n_resamples=N_RESAMPLES, seed=SEED)
    return (f"Best-to-worst WER gap (groups with {MIN_CLIPS}+ clips): {g.worst_group} {g.worst:.4f} - "
            f"{g.best_group} {g.best:.4f} = {g.gap:.4f} [{g.low:.4f}, {g.high:.4f}]. The same two groups came out best "
            f"and worst in {g.same_pair_share:.0%} of resamples. The gap leans high (best and worst are picked on the "
            f"same data), so read it with the interval.")


def heldout_line(items, groups, heldout: set[str], speaker_of: list[str] | None = None) -> str:
    if not heldout:
        return ""
    unknown = heldout - set(groups)
    if unknown:
        raise ValueError(f"held-out group(s) not in the data: {sorted(unknown)}")
    held = pool(items["wer"], [i for name, idx in groups.items() if name in heldout for i in idx], speaker_of)
    seen = pool(items["wer"], [i for name, idx in groups.items() if name not in heldout for i in idx], speaker_of)
    return f"Seen accents WER {_ci(seen)}; held-out accents WER {_ci(held)}"


def paired_lines(labels: list[str], all_items, groups, speaker_of: list[str] | None = None) -> list[str]:
    a, b = labels
    lines = [f"### Paired test: {b} vs {a} (same clips; negative difference = {b} has lower WER)", "",
             f"group | clips | WER {a} | WER {b} | difference [95% CI] | p | significant", "---|---|---|---|---|---|---"]
    sets = {"ALL": list(range(len(all_items[a]["wer"])))} | groups
    for name, idx in sets.items():
        if len(idx) < 2:
            continue
        pa, pb = pool(all_items[a]["wer"], idx, speaker_of), pool(all_items[b]["wer"], idx, speaker_of)
        if len(pa) < 2:
            continue
        r = paired_bootstrap(pa, pb,
                             n_resamples=N_RESAMPLES, seed=SEED)
        lines.append(f"{name} | {len(idx)} | {r.a:.4f} | {r.b:.4f} | {r.difference:+.4f} [{r.low:+.4f}, {r.high:+.4f}] | "
                     f"{r.p_value:.3f} | {'yes' if r.significant else 'no'}")
    return lines


def build(run_specs: list[str], by: str, heldout: set[str], terms: TermList | None, sources: list[str],
          speakers: Path | None = None) -> str:
    runs = load_runs(run_specs)
    first = next(iter(runs.values()))
    speaker_of = None
    if speakers is not None:
        speaker_of, group_col = load_speakers(speakers, first)
        if by == "group":
            for rows in runs.values():
                order = {r["id"]: g for r, g in zip(first, group_col)}
                for r in rows:
                    r["group"] = order[r["id"]]
    groups = groups_of(first, by)
    all_items = {label: clip_items(rows, terms) for label, rows in runs.items()}
    out = ["# V2 fairness table", "",
           f"Inputs: {', '.join(sources)}. Grouped by `{by}`. Bootstrap: {N_RESAMPLES} resamples, seed {SEED}. "
           "WER/CER use ADR-6 normalisation (numbers not converted). "
           + ("Bootstrap items are SPEAKERS (all clips of a speaker re-drawn together)." if speaker_of
              else "Bootstrap items are clips."), ""]
    for label, rows in runs.items():
        items = all_items[label]
        out += group_table(label, rows, items, groups, heldout, terms is not None, speaker_of)
        out += ["", gap_line(items, groups, speaker_of)]
        line = heldout_line(items, groups, heldout, speaker_of)
        if line:
            out += ["", line]
        out.append("")
    if len(runs) == 2:
        out += paired_lines(list(runs), all_items, groups, speaker_of)
    elif len(runs) > 2:
        out.append("(Paired tests need exactly 2 runs; run again with the pair you want to compare.)")
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="V2: per-accent WER with confidence intervals and gaps.")
    parser.add_argument("--run", action="append", default=[], help="LABEL=path.csv (give 1 or 2)")
    parser.add_argument("--by", default="accent")
    parser.add_argument("--heldout", default="", help="comma-separated group names never used in training")
    parser.add_argument("--terms", type=Path, help="medical_terms.csv, adds drug recall")
    parser.add_argument("--speakers", type=Path, help="CSV id,speaker_id,group: bootstrap over speakers; --by group")
    parser.add_argument("--out", type=Path, help="write the Markdown here instead of printing it")
    args = parser.parse_args(argv)
    heldout = {h.strip().lower() for h in args.heldout.split(",") if h.strip()}
    terms = load_terms(args.terms) if args.terms else None
    sources = [f"{spec.partition('=')[0]}={Path(spec.partition('=')[2]).name}" for spec in args.run]
    text = build(args.run, args.by, heldout, terms, sources, args.speakers)
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        print(text, end="")


if __name__ == "__main__":
    main()

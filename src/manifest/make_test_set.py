"""E1: the wider English test set (several accents, clinical + general, held-out accents), from a seed.

Input: text-only indexes of AfriSpeech-200 splits (manifest.server_index writes them; no audio needed).
Output: a manifest CSV (one row per clip) and a counts table for evidence/.

Choices (a proposal until Perfect, the E1 owner, accepts it; written down in learnings/english-asr.md):
  1. Clips come from the TEST split only. The dev split stays free for E3 (choosing the fine-tuning checkpoint)
     and already holds Prosit 3's D1 clips. Train clips are never used here.
  2. Rows of the fairness table (V2), each a "group":
       ghana        twi + akan + akan (fante): ALL test clips (the accent closest to our Twi-speaking users)
       seen:<accent> the 6 accents with the most train clinical clips: 30 clinical + 15 general each
       held-out     accents with NO train clips at all: up to 10 clinical clips per accent, pooled
  3. At most 5 clips per speaker per group and domain, so one talkative speaker cannot decide a group's WER.
  4. Held out means a single-accent label with no train clips; mixed labels ("igbo and yoruba"), variant labels
     ("ijaw(nembe)") and labels that are not an accent ("english", "delta") are left out of every group.
  5. Accent labels are lower-cased and a few spellings of the same accent are merged (ALIASES) before deciding
     what is "held out"; otherwise "isizulu" in test would look unseen next to "zulu" in train.
Same seed + same indexes -> same clips on any machine (rows are sorted by audio_id before sampling, and each
group/domain draws from its own random.Random built from the seed and the group name).

Run (from src/):
  python -m manifest.server_index test ../data/index/test.csv
  python -m manifest.server_index train ../data/index/train.csv      # ~10 min, only accent counts are used
  python -m manifest.make_test_set ../data/index/test.csv ../data/index/train.csv \
      --out ../data/e1/manifest.csv --counts ../evidence/e1-test-set-counts.md
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

SEED = 42
MAX_PER_SPEAKER = 5
SEEN_ACCENTS = 6
SEEN_N = {"clinical": 30, "general": 15}
HELD_OUT_PER_ACCENT = 10
HELD_OUT_MIN_CLIPS = 5      # a held-out accent needs at least 5 test clinical clips to be included
GHANA = {"twi", "akan", "akan (fante)"}
ALIASES = {  # spelling variants of the same accent label in AfriSpeech-200
    "isizulu": "zulu", "isixhosa": "xhosa", "kiswahili": "swahili", "tswana": "setswana", "sesotho": "sotho",
    "estako": "etsako", "ishan": "esan", "ngas": "angas", "okirika": "okrika", "tshivenda": "venda",
}
NOT_ONE_ACCENT = {"english", "delta"}  # "english" is not an African-language accent; Delta is a state, not a language


def is_single_accent(accent: str) -> bool:
    """False for mixed or variant labels ("igbo and yoruba", "yoruba, hausa", "bassa-nge/nupe", "ijaw(nembe)"):
    their speakers may share an accent the model has seen, so they cannot count as held out."""
    return accent not in NOT_ONE_ACCENT and not any(sep in accent for sep in (" and ", ",", "/", "("))


MANIFEST_COLUMNS = ["id", "split", "row_idx", "reference", "accent", "accent_label", "group", "domain",
                    "duration", "speaker_id", "gender"]


def norm_accent(label: str) -> str:
    a = " ".join(label.strip().lower().split())
    return ALIASES.get(a, a)


@dataclass(frozen=True)
class Clip:
    row: dict

    @property
    def accent(self) -> str:
        return norm_accent(self.row["accent"])


def read_index(path: str | Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def train_accent_counts(train_rows: list[dict]) -> Counter:
    return Counter((norm_accent(r["accent"]), r["domain"]) for r in train_rows)


def capped_sample(rows: list[dict], n: int | None, rng: random.Random, max_per_speaker: int) -> list[dict]:
    """Shuffle (after sorting by audio_id), then take clips in order, skipping a speaker who already has
    max_per_speaker clips, until n are taken (n=None: take all that the cap allows)."""
    pool = sorted(rows, key=lambda r: r["audio_id"])
    rng.shuffle(pool)
    per_speaker, out = Counter(), []
    for r in pool:
        if n is not None and len(out) == n:
            break
        if per_speaker[r["speaker_id"]] >= max_per_speaker:
            continue
        per_speaker[r["speaker_id"]] += 1
        out.append(r)
    return out


def rng_for(seed: int, *names: str) -> random.Random:
    """Independent stream per group, so changing one group never changes another group's clips."""
    digest = hashlib.sha256("|".join([str(seed), *names]).encode()).hexdigest()
    return random.Random(int(digest[:16], 16))


def plan_groups(test_rows: list[dict], train_counts: Counter, seen_k: int = SEEN_ACCENTS) -> dict[str, set[str]]:
    """Which accents form which group. Seen = most train clinical clips among accents with enough test clips."""
    test_accents = Counter(norm_accent(r["accent"]) for r in test_rows if r["domain"] == "clinical")
    train_total = Counter()
    for (accent, _domain), n in train_counts.items():
        train_total[accent] += n
    candidates = [a for a in test_accents if a not in GHANA and train_counts[(a, "clinical")] > 0
                  and test_accents[a] >= SEEN_N["clinical"]]
    seen = sorted(candidates, key=lambda a: (-train_counts[(a, "clinical")], a))[:seen_k]
    held_out = sorted(a for a in test_accents if a not in GHANA and train_total[a] == 0 and is_single_accent(a)
                      and test_accents[a] >= HELD_OUT_MIN_CLIPS)
    groups = {"ghana": set(GHANA)}
    groups.update({f"seen:{a}": {a} for a in seen})
    groups["held-out"] = set(held_out)
    return groups


def select(test_rows: list[dict], groups: dict[str, set[str]], seed: int = SEED,
           max_per_speaker: int = MAX_PER_SPEAKER) -> list[dict]:
    chosen = []
    for group, accents in groups.items():
        for domain in ("clinical", "general"):
            rows = [r for r in test_rows if r["domain"] == domain and norm_accent(r["accent"]) in accents]
            if group == "ghana":
                picked = capped_sample(rows, None, rng_for(seed, group, domain), max_per_speaker=10**9)
            elif group == "held-out":
                if domain == "general":
                    continue  # held-out accents are scored on clinical speech only (the project's domain)
                picked = []
                for accent in sorted(accents):
                    own = [r for r in rows if norm_accent(r["accent"]) == accent]
                    picked += capped_sample(own, HELD_OUT_PER_ACCENT, rng_for(seed, group, accent), max_per_speaker)
            else:
                picked = capped_sample(rows, SEEN_N[domain], rng_for(seed, group, domain), max_per_speaker)
            chosen += [dict(r, group=group) for r in picked]
    ids = [r["audio_id"] for r in chosen]
    if len(ids) != len(set(ids)):
        raise ValueError("a clip was chosen twice")
    return chosen


def manifest_rows(chosen: list[dict], split: str = "test") -> list[dict]:
    return [{"id": r["audio_id"], "split": split, "row_idx": r.get("row_idx", ""), "reference": r["transcript"],
             "accent": norm_accent(r["accent"]), "accent_label": r["accent"], "group": r["group"],
             "domain": r["domain"], "duration": f"{float(r['duration']):.2f}", "speaker_id": r["speaker_id"],
             "gender": r["gender"]} for r in chosen]


def counts_table(rows: list[dict], groups: dict[str, set[str]], train_counts: Counter) -> str:
    cells = defaultdict(list)
    for r in rows:
        cells[(r["group"], r["domain"])].append(r)
    lines = ["| group | accents | domain | clips | speakers | minutes | train clips of these accents (clinical / general) |",
             "|---|---|---|---|---|---|---|"]
    for group, accents in groups.items():
        for domain in ("clinical", "general"):
            cell = cells.get((group, domain), [])
            if not cell:
                continue
            clin = sum(train_counts[(a, "clinical")] for a in accents)
            gen = sum(train_counts[(a, "general")] for a in accents)
            shown = ", ".join(sorted(accents)) if len(accents) <= 4 else f"{len(accents)} accents (listed below)"
            lines.append(f"| {group} | {shown} | {domain} | {len(cell)} | {len({r['speaker_id'] for r in cell})} | "
                         f"{sum(float(r['duration']) for r in cell) / 60:.1f} | {clin} / {gen} |")
    total = len(rows)
    lines.append(f"| **total** | | | **{total}** | {len({r['speaker_id'] for r in rows})} | "
                 f"{sum(float(r['duration']) for r in rows) / 60:.1f} | |")
    return "\n".join(lines)


def id_fingerprint(rows: list[dict]) -> str:
    """sha256 of the sorted clip ids: two people who get the same fingerprint have the same test set."""
    return hashlib.sha256("\n".join(sorted(r["id"] for r in rows)).encode()).hexdigest()[:16]


def write_csv(rows: list[dict], path: str | Path, columns: list[str]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=columns)
        w.writeheader()
        for r in rows:
            w.writerow({c: r[c] for c in columns})


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("test_index", type=Path)
    ap.add_argument("train_index", type=Path)
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--out", type=Path, required=True, help="manifest CSV (under data/, git-ignored)")
    ap.add_argument("--counts", type=Path, help="markdown counts table for evidence/")
    args = ap.parse_args(argv)

    test_rows, train_rows = read_index(args.test_index), read_index(args.train_index)
    train_counts = train_accent_counts(train_rows)
    groups = plan_groups(test_rows, train_counts)
    rows = manifest_rows(select(test_rows, groups, seed=args.seed))
    write_csv(rows, args.out, MANIFEST_COLUMNS)
    text = "\n".join([
        "# E1 test set: counts per group (AfriSpeech-200 test split, text index only)", "",
        f"Seed {args.seed}; at most {MAX_PER_SPEAKER} clips per speaker per seen/held-out cell; "
        f"test index {len(test_rows)} rows; train index {len(train_rows)} rows.",
        f"Clip-id fingerprint (sha256 of sorted ids, first 16 hex): `{id_fingerprint(rows)}`", "",
        counts_table(rows, groups, train_counts), "",
        "Held-out accents (no train clips after merging spellings): " + ", ".join(sorted(groups["held-out"])) + ".",
        "Command: `python -m manifest.make_test_set <test.csv> <train.csv> --out <manifest.csv> --counts <this file>`",
    ])
    if args.counts:
        args.counts.parent.mkdir(parents=True, exist_ok=True)
        args.counts.write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()

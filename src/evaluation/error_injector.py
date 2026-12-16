"""Inject ASR-style errors into a correct transcript at a chosen WER (PLAN V3; experiment X3, the WER curve).

In one sentence: we take a script's correct turns and damage them on purpose, so we can ask "how good is the note
when the transcript has 5%, 10%, 20% ... word errors?" without needing audio for every level.

Why here: RQ3 asks how ASR errors turn into wrong or missing facts in the note. Real ASR gives us one WER per system;
injected errors give a whole curve, with the gold facts known. ADR-9 option 2 (proposed): the report must say these
errors are simulated, and X7 checks real recorded consultations against the curve.

How (all choices are parameters, so a sensitivity run can vary them):
1. The note generator sees the transcript the way real ASR writes it: case, punctuation and decimals such as "38.9"
   are kept (Whisper keeps them). Only the WER is measured on the ADR-6 normalised form (lower case, no
   punctuation), so the 0% level is the gold text itself. We damage whole space-separated words; a word like
   "38.9" or "co-amoxiclav" counts as 2 words after ADR-6 normalising, so it is only ever substituted in one part
   (one counted error), never deleted (that would count 2). Fixed after review on PR #10 (Nana, 2026-12-16): the
   first version normalised the generator's transcript too, which split "38.9" into "38 9" at 0%.
2. Number of errors E = round(target_wer x N), N = words in the transcript. E is split into substitutions,
   deletions and insertions by MIX (default 60/20/20 %, an assumption; replace it with the mix measured in E2 with
   --mix-from, see below).
3. Positions: each word can be hit at most once. Drug names (from the medical term list) get DRUG_WEIGHT times the
   chance of other words (default 3), because drug errors are the ones that hurt patients.
4. A substitution changes the word:
   - a number becomes a different number (a dose error: "500" -> "50" or "5000" or "400" ...);
   - otherwise, with probability NEAR_MISS (default 0.7), a 1-letter change that sounds close (Whisper's errors in
     Prosit 3 were mostly like this: laxative -> lexative, fibroblasts -> fibroplasts, tumour -> tumor);
   - otherwise, another word from the same consultation (a "far" confusion).
5. Insertions add a short common word ("the", "and", "a", ...) and are never placed next to a deletion, so the WER
   alignment cannot merge an insertion and a deletion into one substitution.
6. The measured WER (our own wer.py) is checked against the target: tests require it within +-0.02.

Worked example: 50 words, target 0.10 -> E = 5 errors -> 60/20/20 -> 3 S, 1 D, 1 I -> measured (3 + 1 + 1) / 50 = 0.10.

--mix-from CSV: read a transcripts CSV (id, reference, hypothesis; e.g. Perfect's E2 output) and use its S:D:I
proportions instead of the default. Spoken punctuation ("full stop", "comma") is dictation, not conversation, so
those insertions are left out of the count.

Command (writes one JSON per script, level and seed, plus a summary CSV):
  python -m evaluation.error_injector --scripts data_scripts/consultations --out runs/x3 --levels 0 0.05 0.1 0.2 0.3 0.4 --seeds 1 2 3
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import re
from dataclasses import dataclass
from pathlib import Path

from evaluation.wer import align, words

DEFAULT_MIX = (0.6, 0.2, 0.2)  # substitutions, deletions, insertions (assumption until E2)
DRUG_WEIGHT = 3.0
NEAR_MISS = 0.7
INSERT_WORDS = ["the", "and", "a", "is", "of", "to", "in", "on", "it", "for"]
SPOKEN_PUNCTUATION = {"full", "stop", "comma", "coma", "hyphen", "underscore", "stock"}
VOWELS = "aeiou"
CONSONANT_SWAPS = {"b": "p", "p": "b", "d": "t", "t": "d", "g": "k", "k": "g", "v": "f", "f": "v", "s": "z",
                   "z": "s", "l": "r", "r": "l", "m": "n", "n": "m"}


@dataclass
class Injected:
    turns: list[str]  # damaged text per turn, as the note generator sees it (case, punctuation, decimals kept)
    reference_turns: list[str]  # gold text per turn, unchanged
    planned: tuple[int, int, int]  # S, D, I we tried to make
    measured_wer: float
    n_words: int


def split_errors(total: int, mix: tuple[float, float, float]) -> tuple[int, int, int]:
    """Split `total` errors into S, D, I by `mix`, rounding by largest remainder so they add up exactly."""
    if total < 0:
        raise ValueError("number of errors cannot be negative")
    if abs(sum(mix) - 1) > 1e-9 or min(mix) < 0:
        raise ValueError(f"mix must be 3 non-negative shares adding to 1, got {mix}")
    raw = [total * m for m in mix]
    counts = [int(r) for r in raw]
    order = sorted(range(3), key=lambda k: raw[k] - counts[k], reverse=True)
    for k in order[: total - sum(counts)]:
        counts[k] += 1
    return counts[0], counts[1], counts[2]


def change_number(token: str, rng: random.Random) -> str:
    """A different number: drop, add or change one digit ("500" -> "50", "5000" or "400")."""
    options = set()
    if len(token) > 1:
        options.add(token[:-1])
    options.add(token + "0")
    for i, ch in enumerate(token):
        for d in "0123456789":
            if d != ch and not (i == 0 and d == "0"):
                options.add(token[:i] + d + token[i + 1 :])
    options.discard(token)
    return rng.choice(sorted(options))


def near_miss(token: str, rng: random.Random) -> str:
    """Change one letter the way a recogniser might mishear it: vowel to vowel, or a similar-sounding consonant."""
    places = [i for i, ch in enumerate(token) if ch in VOWELS or ch in CONSONANT_SWAPS]
    if not places:
        return token + "s"
    i = rng.choice(places)
    ch = token[i]
    new = rng.choice([v for v in VOWELS if v != ch]) if ch in VOWELS else CONSONANT_SWAPS[ch]
    return token[:i] + new + token[i + 1 :]


_DECIMAL = re.compile(r"^\d+\.\d+$")


def substitute(token: str, vocabulary: list[str], rng: random.Random) -> str:
    if token.isdigit():
        return change_number(token, rng)
    if _DECIMAL.match(token):  # "38.9": change one side only, so ADR-6 scoring counts one error
        whole, frac = token.split(".")
        if rng.random() < 0.5:
            return change_number(whole, rng) + "." + frac
        return whole + "." + change_number(frac, rng)
    if rng.random() < NEAR_MISS or len(set(vocabulary) - {token}) == 0:
        new = near_miss(token, rng)
    else:
        new = rng.choice(sorted(set(vocabulary) - {token}))
    return new if new != token else token + "s"


def _weighted_sample(weights: list[float], k: int, rng: random.Random) -> list[int]:
    """Pick k different positions, each with chance proportional to its weight."""
    chosen: list[int] = []
    pool = list(range(len(weights)))
    w = list(weights)
    for _ in range(k):
        i = rng.choices(range(len(pool)), weights=w)[0]
        chosen.append(pool.pop(i))
        w.pop(i)
    return chosen


def inject(
    turn_texts: list[str],
    target_wer: float,
    seed: int,
    mix: tuple[float, float, float] = DEFAULT_MIX,
    drug_words: set[str] | None = None,
    drug_weight: float = DRUG_WEIGHT,
) -> Injected:
    """Damage a list of turns to reach `target_wer` over all their words. Same seed, same output.

    The WER alignment sometimes finds a cheaper explanation than the edits we made (e.g. two neighbouring edits
    counted as one), so the measured WER can come out a little low. We then plan 1, 2, 3 ... extra errors (same seed,
    at most 20 extra) until the measured count reaches the target, and keep the try closest to the target.
    """
    n = len([w for text in turn_texts for w in words(text)])
    if n == 0:
        raise ValueError("the transcript has no words")
    wanted = round(target_wer * n)
    best: Injected | None = None
    for extra in range(21):  # the alignment never counts MORE errors than we made, so we only ever add
        result = _inject_once(turn_texts, target_wer, seed, mix, drug_words, drug_weight, extra)
        if best is None or abs(result.measured_wer - target_wer) < abs(best.measured_wer - target_wer):
            best = result
        if round(result.measured_wer * n) >= wanted:
            break
    return best


def _inject_once(
    turn_texts: list[str],
    target_wer: float,
    seed: int,
    mix: tuple[float, float, float] = DEFAULT_MIX,
    drug_words: set[str] | None = None,
    drug_weight: float = DRUG_WEIGHT,
    extra: int = 0,
) -> Injected:
    """One try: plan round(target_wer x N) + extra errors and apply them."""
    if not 0 <= target_wer <= 1:
        raise ValueError("target WER must be between 0 and 1")
    rng = random.Random(seed)
    # display tokens: (turn, raw word, its ADR-6 scoring words)
    tokens = [(t, raw, words(raw)) for t, text in enumerate(turn_texts) for raw in text.split()]
    n = sum(len(ws) for _, _, ws in tokens)  # N as ADR-6 WER counts it
    if n == 0:
        raise ValueError("the transcript has no words")
    n_sub, n_del, n_ins = split_errors(max(0, round(target_wer * n) + extra), mix)
    hittable = [i for i, (_, _, ws) in enumerate(tokens) if ws]
    deletable = {i for i, (_, _, ws) in enumerate(tokens) if len(ws) == 1}
    if n_sub + n_del > len(hittable) or n_del > len(deletable):
        raise ValueError(f"cannot make {n_sub + n_del} substitutions and deletions in {n} words")

    drug_words = drug_words or set()
    weights = [drug_weight if any(w in drug_words for w in tokens[i][2]) else 1.0 for i in hittable]
    hit = [hittable[k] for k in _weighted_sample(weights, n_sub + n_del, rng)]
    rng.shuffle(hit)
    # deletions only on one-word tokens; if a multi-word token landed in the deletion share, swap it out
    del_at = [i for i in hit if i in deletable][:n_del]
    sub_at = set(i for i in hit if i not in del_at)
    if len(del_at) < n_del:
        spare = [i for i in hittable if i in deletable and i not in sub_at and i not in del_at]
        del_at += rng.sample(spare, n_del - len(del_at))
        while len(sub_at) > n_sub:
            sub_at.discard(max(sub_at, key=lambda i: (i in deletable, i)))
    del_at = set(del_at)

    # insertion slots: before token i (0..len), never touching a deleted token
    slots = [i for i in range(len(tokens) + 1) if i not in del_at and (i - 1) not in del_at]
    if n_ins and not slots:
        raise ValueError("no place left for insertions")
    ins_before = [rng.choice(slots) for _ in range(n_ins)]

    vocabulary = sorted({ws[0] for _, _, ws in tokens if len(ws) == 1 and not ws[0].isdigit()})
    out: list[list[str]] = [[] for _ in turn_texts]
    for i, (turn, raw, ws) in enumerate(tokens):
        for _ in range(ins_before.count(i)):
            out[turn].append(rng.choice(INSERT_WORDS))
        if i in del_at:
            continue
        out[turn].append(_substitute_raw(raw, ws, vocabulary, rng) if i in sub_at else raw)
    for _ in range(ins_before.count(len(tokens))):
        out[tokens[-1][0]].append(rng.choice(INSERT_WORDS))

    reference = list(turn_texts)
    damaged = [" ".join(ws) for ws in out]
    measured = align(words(" ".join(reference)), words(" ".join(damaged))).wer
    return Injected(damaged, reference, (n_sub, n_del, n_ins), measured, n)


_CORE = re.compile(r"^(\W*)(.*?)(\W*)$", re.S)


def _substitute_raw(raw: str, scoring: list[str], vocabulary: list[str], rng: random.Random) -> str:
    """Substitute inside the punctuation around a word ("38.9," -> "38.5,"; "Paracetamol." -> "Paracetamal.")."""
    lead, core, trail = _CORE.match(raw).groups()
    if len(scoring) == 1:
        new = substitute(core.lower() if not core.isdigit() else core, vocabulary, rng)
        if core[:1].isupper() and not new[:1].isdigit():
            new = new[:1].upper() + new[1:]
    elif _DECIMAL.match(core):
        new = substitute(core, vocabulary, rng)
    else:  # e.g. "co-amoxiclav": one-letter change in one part only, so it stays one counted error
        new = core
        for _ in range(10):
            new = near_miss(core, rng)
            if len(words(new)) == len(scoring) and sum(a != b for a, b in zip(words(new), scoring)) == 1:
                break
    return lead + new + trail


def mix_from_csv(csv_path: str | Path) -> tuple[float, float, float]:
    """S:D:I shares measured on a transcripts CSV (id, reference, hypothesis), spoken punctuation left out."""
    s = d = i = 0
    with open(csv_path, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            for op, ref_word, hyp_word in align(words(row["reference"]), words(row["hypothesis"] or "")).alignment:
                if op == "sub" and hyp_word not in SPOKEN_PUNCTUATION:
                    s += 1
                elif op == "del":
                    d += 1
                elif op == "ins" and hyp_word not in SPOKEN_PUNCTUATION:
                    i += 1
    total = s + d + i
    if total == 0:
        raise ValueError(f"{csv_path}: no errors to learn a mix from")
    return s / total, d / total, i / total


def drug_words_from_terms(csv_path: str | Path) -> set[str]:
    """Single words of every drug in the medical term list (e.g. "artemether", "lumefantrine", "amlodipine")."""
    found: set[str] = set()
    with open(csv_path, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["category"] == "drug":
                found.update(words(row["term"]))
    return found


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Inject ASR-style errors into the consultation scripts (X3).")
    parser.add_argument("--scripts", type=Path, required=True, help="folder with c*.json scripts")
    parser.add_argument("--out", type=Path, required=True, help="output folder (not committed; rebuilt by seed)")
    parser.add_argument("--levels", type=float, nargs="+", default=[0, 0.05, 0.1, 0.2, 0.3, 0.4])
    parser.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3])
    parser.add_argument("--terms", type=Path, help="medical_terms.csv, to weight drug names")
    parser.add_argument("--mix-from", type=Path, help="transcripts CSV to learn the S:D:I mix from (e.g. E2)")
    args = parser.parse_args(argv)

    mix = mix_from_csv(args.mix_from) if args.mix_from else DEFAULT_MIX
    drugs = drug_words_from_terms(args.terms) if args.terms else set()
    args.out.mkdir(parents=True, exist_ok=True)
    rows = []
    for path in sorted(args.scripts.glob("c*.json")):
        script = json.loads(path.read_text(encoding="utf-8"))
        texts = [t["text"] for t in script["turns"]]
        for level in args.levels:
            for seed in args.seeds:
                result = inject(texts, level, seed, mix, drugs)
                name = f"{script['consultation_id']}_wer{level:.2f}_seed{seed}"
                transcript = {
                    "consultation_id": script["consultation_id"],
                    "source": f"error_injector target_wer={level} seed={seed} mix={[round(m, 3) for m in mix]}",
                    "turns": [
                        {"turn_id": t["turn_id"], "speaker": t["speaker"], "language": t["language"], "text": text}
                        for t, text in zip(script["turns"], result.turns)
                    ],
                }
                (args.out / f"{name}.json").write_text(json.dumps(transcript, ensure_ascii=False, indent=1), "utf-8")
                rows.append([script["consultation_id"], level, seed, result.n_words, *result.planned,
                             f"{result.measured_wer:.4f}"])
    with open(args.out / "summary.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["consultation_id", "target_wer", "seed", "n_words", "S", "D", "I", "measured_wer"])
        writer.writerows(rows)
    print(f"mix S/D/I = {tuple(round(m, 3) for m in mix)}; drug words weighted: {len(drugs)}")
    print(f"wrote {len(rows)} transcripts to {args.out}")
    worst = max(rows, key=lambda r: abs(float(r[-1]) - r[1]))
    print(f"largest |measured - target|: {abs(float(worst[-1]) - worst[1]):.4f} ({worst[0]}, target {worst[1]}, seed {worst[2]})")


if __name__ == "__main__":
    main()

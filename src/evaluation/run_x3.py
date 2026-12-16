"""X3, the WER curve: how note quality falls as transcripts get worse (PLAN V3, docs/sprint-plan.md X3).

In one sentence: for each WER level we measure (a) how many gold facts are still readable in the damaged transcript
and (b) how many gold facts the note written from it contains, and how many of its sentences nothing backs up.

Why here: RQ3. Part (a) is a ceiling: a note can only report a fact that survived in the transcript (unless the LLM
guesses). Part (b) is the real result once N1 writes notes. The gap between them shows whether the LLM repairs
errors (b above a) or adds damage of its own (b below a).

(a) Fact survival, per WER level:
  For every gold fact, look at the turn it comes from (`turn_id`). A fact is READABLE in a turn if the V1 evaluator's
  rule (note_metrics.match_fact: anchors, 60% coverage, polarity) finds it there. Facts and turns are first
  normalised the same way as WER (ADR-6) on both sides, so case and punctuation never decide a match
  (the injected transcripts keep them, like real ASR output; "38.9" becomes "38 9" on both sides).
  Only facts readable in the GOLD turn count (a fact said in Twi, e.g. "atiridii" for fever, is not readable
  in English words even at 0% WER; that is the bilingual problem, reported separately as "not checkable").
  survival = facts still readable in the damaged turn / facts readable in the gold turn

(b) Note quality, per WER level (needs N1's notes):
  notes are JSON files named <consultation>_wer<level>_seed<seed>.json, the same names as the injected transcripts,
  holding a list of sentences (architecture interface 3). Scored with note_metrics.score_note against the gold facts.

Each table row has a 95% bootstrap interval over (script, seed) items (evaluation.stats).

Commands:
  python -m evaluation.run_x3 survival --scripts data_scripts/consultations --transcripts runs/x3 --terms src/evaluation/medical_terms.csv
  python -m evaluation.run_x3 notes    --scripts data_scripts/consultations --notes runs/x3-notes --terms src/evaluation/medical_terms.csv
"""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from evaluation.note_metrics import match_fact, score_note
from evaluation.stats import bootstrap_ci
from evaluation.term_recall import DEFAULT_TERMS_CSV, TermList, load_terms
from evaluation.wer import normalise

NAME = re.compile(r"^(?P<cid>c\d+)_wer(?P<level>\d+\.\d+)_seed(?P<seed>\d+)\.json$")


@dataclass
class Survival:
    readable_gold: int  # facts readable in their gold turn
    readable_damaged: int  # of those, still readable after damage
    not_checkable: int  # facts not readable even in the gold turn (e.g. said in Twi)


def fact_survival(script: dict, damaged_turns: list[dict], terms: TermList) -> Survival:
    """Count gold facts that are readable in their source turn before and after damage."""
    gold = {t["turn_id"]: normalise(t["text"]) for t in script["turns"]}
    damaged = {t["turn_id"]: normalise(t["text"]) for t in damaged_turns}
    if set(gold) != set(damaged):
        raise ValueError(f"{script['consultation_id']}: damaged transcript has different turn IDs")
    readable = survived = unchecked = 0
    for fact in script["key_facts"]:
        value = normalise(fact["value"])
        if not match_fact(value, gold[fact["turn_id"]], terms).found:
            unchecked += 1
            continue
        readable += 1
        survived += match_fact(value, damaged[fact["turn_id"]], terms).found
    return Survival(readable, survived, unchecked)


def parse_name(path: Path) -> tuple[str, float, int]:
    m = NAME.match(path.name)
    if not m:
        raise ValueError(f"{path.name}: expected <consultation>_wer<level>_seed<seed>.json")
    return m["cid"], float(m["level"]), int(m["seed"])


def load_scripts(folder: Path) -> dict[str, dict]:
    scripts = {}
    for path in sorted(folder.glob("c*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        scripts[data["consultation_id"]] = data
    if not scripts:
        raise FileNotFoundError(f"no c*.json scripts in {folder}")
    return scripts


def _files(folder: Path) -> list[Path]:
    files = sorted(p for p in folder.glob("c*_wer*_seed*.json"))
    if not files:
        raise FileNotFoundError(f"no <consultation>_wer<level>_seed<seed>.json files in {folder}")
    return files


def survival_table(scripts: dict[str, dict], folder: Path, terms: TermList) -> list[str]:
    items: dict[float, list[tuple[float, float]]] = defaultdict(list)
    unchecked: dict[float, int] = defaultdict(int)
    for path in _files(folder):
        cid, level, _ = parse_name(path)
        turns = json.loads(path.read_text(encoding="utf-8"))["turns"]
        s = fact_survival(scripts[cid], turns, terms)
        items[level].append((s.readable_damaged, s.readable_gold))
        unchecked[level] += s.not_checkable
    lines = ["target WER | items | facts readable (gold) | still readable | survival [95% CI] | not checkable",
             "---|---|---|---|---|---"]
    for level in sorted(items):
        rows = items[level]
        ci = bootstrap_ci(rows)
        lines.append(f"{level:.2f} | {len(rows)} | {int(sum(d for _, d in rows))} | {int(sum(n for n, _ in rows))} | "
                     f"{ci} | {unchecked[level]}")
    return lines


def notes_table(scripts: dict[str, dict], folder: Path, terms: TermList) -> list[str]:
    recall: dict[float, list[tuple[float, float]]] = defaultdict(list)
    unsupported: dict[float, list[tuple[float, float]]] = defaultdict(list)
    for path in _files(folder):
        cid, level, _ = parse_name(path)
        note = json.loads(path.read_text(encoding="utf-8"))
        s = score_note(note, scripts[cid], terms)
        recall[level].append((len(s.facts_found), s.facts_total))
        unsupported[level].append((len(s.unsupported), len(s.sentences)))
    lines = ["target WER | notes | fact recall [95% CI] | unsupported-sentence rate [95% CI]", "---|---|---|---"]
    for level in sorted(recall):
        lines.append(f"{level:.2f} | {len(recall[level])} | {bootstrap_ci(recall[level])} | "
                     f"{bootstrap_ci(unsupported[level])}")
    return lines


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="X3: fact survival and note quality per WER level.")
    parser.add_argument("what", choices=["survival", "notes"])
    parser.add_argument("--scripts", type=Path, required=True)
    parser.add_argument("--transcripts", type=Path, help="folder of injected transcripts (for survival)")
    parser.add_argument("--notes", type=Path, help="folder of N1 notes named like the transcripts (for notes)")
    parser.add_argument("--terms", type=Path, default=DEFAULT_TERMS_CSV)
    args = parser.parse_args(argv)
    scripts = load_scripts(args.scripts)
    terms = load_terms(args.terms)
    if args.what == "survival":
        if not args.transcripts:
            parser.error("survival needs --transcripts")
        print("\n".join(survival_table(scripts, args.transcripts, terms)))
    else:
        if not args.notes:
            parser.error("notes needs --notes")
        print("\n".join(notes_table(scripts, args.notes, terms)))


if __name__ == "__main__":
    main()

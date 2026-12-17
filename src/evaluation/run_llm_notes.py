"""Score N1's real LLM notes: the X3 note curve and V3 (clean vs damaged), plus V4 on LLM notes.

In one sentence: every note N1 wrote is scored against the script's gold facts (V1 evaluator), and the N2 grounding
check is run on it against the transcript the model actually saw, so we can see whether N2 flags what the
evaluator says nothing backs up.

Why here: RQ3 (how recognition errors reach the note) and RQ2 (does the grounding check catch invented content in
real notes, not only in the 47 we planted ourselves).

Inputs (none committed; the commands in the evidence file rebuild them):
  --notes     folder with one note per run, named like the transcript it came from: either
              <cid>_wer<level>_seed<seed>.json (evidence/n1-notes) or <cid>_wer<level>_seed<seed>/<cid>_note.json
              (as notes.generate writes them),
              plus a "clean" folder of notes written from the gold scripts (counted as WER 0, seed 0).
  --transcripts  folders holding the damaged transcripts (<cid>_wer<level>_seed<seed>.json).
  --scripts   the gold scripts c01-c10.

V4 here has no hand-made answer key. "Unsupported" comes from the V1 evaluator (no gold fact backs the sentence).
That evaluator is itself a string rule, so the agreement table is an estimate, and the hand check of 20 sentences
(PLAN V3) is what tells us how far to trust it.

Command (from src/):
  python -m evaluation.run_llm_notes --scripts ../data_scripts/consultations --notes <runs/n1> \
      --transcripts <runs/x3-measured> <runs/x3-e3mix> --terms evaluation/medical_terms.csv
"""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

from evaluation.note_metrics import score_note
from evaluation.run_x3 import load_scripts
from evaluation.stats import bootstrap_ci
from evaluation.term_recall import TermList, load_terms
from notes.grounding import check_note, load_drugs

RUN = re.compile(r"^(?P<cid>c\d+)_wer(?P<level>\d+\.\d+)_seed(?P<seed>\d+)$")


def collect(notes_dir: Path, transcript_dirs: list[Path], scripts: dict[str, dict]) -> list[dict]:
    """One item per note: its level, seed, sentences, and the turns the model was given."""
    transcripts = {}
    for folder in transcript_dirs:
        for path in folder.glob("c*_wer*_seed*.json"):
            transcripts[path.stem] = json.loads(path.read_text(encoding="utf-8"))["turns"]
    items = []
    for run in sorted(notes_dir.iterdir()):
        if run.is_file() and RUN.match(run.stem):      # flat layout: <cid>_wer<level>_seed<seed>.json
            m = RUN.match(run.stem)
            items.append({"cid": m["cid"], "level": float(m["level"]), "seed": int(m["seed"]),
                          "record": json.loads(run.read_text(encoding="utf-8")), "turns": transcripts[run.stem]})
            continue
        if not run.is_dir():
            continue
        if run.name == "clean":
            for path in sorted(run.glob("c*_note.json")):
                record = json.loads(path.read_text(encoding="utf-8"))
                cid = record["consultation_id"]
                items.append({"cid": cid, "level": 0.0, "seed": 0, "record": record, "turns": scripts[cid]["turns"]})
            continue
        m = RUN.match(run.name)
        if not m:
            continue
        cid = m["cid"]
        path = run / f"{cid}_note.json"
        if not path.exists():
            continue
        items.append({"cid": cid, "level": float(m["level"]), "seed": int(m["seed"]),
                      "record": json.loads(path.read_text(encoding="utf-8")), "turns": transcripts[run.name]})
    return items


def evaluate(items: list[dict], scripts: dict[str, dict], terms: TermList, drugs: set[str]) -> dict:
    by_level = defaultdict(lambda: {"recall": [], "unsupported": [], "flagged": [], "failed": 0, "n": 0})
    pairs = defaultdict(int)          # (evaluator unsupported?, N2 verdict) -> count
    examples = []
    for it in items:
        row = by_level[it["level"]]
        row["n"] += 1
        note = it["record"].get("note") or []
        if it["record"].get("problems") and not note:
            row["failed"] += 1
            continue
        score = score_note(note, scripts[it["cid"]], terms)
        verdicts = check_note(note, it["turns"], tiers="ab", drugs=drugs)
        row["recall"].append((len(score.facts_found), score.facts_total))
        row["unsupported"].append((len(score.unsupported), len(score.sentences)))
        row["flagged"].append((sum(v.flagged for v in verdicts), len(verdicts)))
        for check, verdict in zip(score.sentences, verdicts):
            key = ("unsupported" if not check.supported else "supported", verdict.verdict)
            pairs[key] += 1
            if key == ("unsupported", "supported") and len(examples) < 8:
                examples.append((it["cid"], it["level"], it["seed"], check.text))
    return {"by_level": by_level, "pairs": pairs, "examples": examples}


def ci(items: list[tuple[float, float]]) -> str:
    """Pooled ratio with a bootstrap interval; a single item has no interval."""
    if len(items) < 2:
        return "-" if not items else f"{sum(n for n, _ in items) / sum(d for _, d in items):.4f} [n=1]"
    return str(bootstrap_ci(items))


def report(result: dict) -> list[str]:
    lines = ["## Notes per WER level (X3 note curve; WER 0 = notes from the clean scripts, V3 'perfect')", "",
             "WER | notes | failed | fact recall [95% CI] | unsupported-sentence rate [95% CI] | "
             "N2 flagged rate [95% CI]", "---|---|---|---|---|---"]
    for level in sorted(result["by_level"]):
        r = result["by_level"][level]
        lines.append(f"{level:.2f} | {r['n']} | {r['failed']} | {ci(r['recall'])} | "
                     f"{ci(r['unsupported'])} | {ci(r['flagged'])}")
    p = result["pairs"]
    lines += ["", "## V4 on LLM notes: V1 evaluator (gold facts) vs N2 grounding check (transcript only), all notes",
              "", "evaluator \\ N2 | supported | flagged | unverifiable", "---|---|---|---"]
    for ev in ("supported", "unsupported"):
        lines.append(f"{ev} | {p[(ev, 'supported')]} | {p[(ev, 'flagged')]} | {p[(ev, 'unverifiable')]}")
    unsup = sum(p[("unsupported", v)] for v in ("supported", "flagged", "unverifiable"))
    sup = sum(p[("supported", v)] for v in ("supported", "flagged", "unverifiable"))
    if unsup:
        lines.append(f"\nShare of evaluator-unsupported sentences that N2 flags: {p[('unsupported', 'flagged')]}/{unsup}"
                     f" = {p[('unsupported', 'flagged')] / unsup:.3f}")
    if sup:
        lines.append(f"Share of evaluator-supported sentences that N2 flags: {p[('supported', 'flagged')]}/{sup}"
                     f" = {p[('supported', 'flagged')] / sup:.3f}")
    lines += ["", "Examples the evaluator calls unsupported but N2 passes (first 8):"]
    lines += [f"- {cid} WER {lvl:.2f} seed {seed}: {text}" for cid, lvl, seed, text in result["examples"]]
    return lines


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--scripts", type=Path, required=True)
    ap.add_argument("--notes", type=Path, required=True)
    ap.add_argument("--transcripts", type=Path, nargs="+", required=True)
    ap.add_argument("--terms", type=Path, required=True)
    args = ap.parse_args(argv)
    scripts = load_scripts(args.scripts)
    items = collect(args.notes, args.transcripts, scripts)
    result = evaluate(items, scripts, load_terms(args.terms), load_drugs(args.terms))
    print("\n".join(report(result)))


if __name__ == "__main__":
    main()

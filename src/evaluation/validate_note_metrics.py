"""Check the note EVALUATOR (note_metrics) before we trust it on LLM notes (PLAN V1; evidence for X3 to X7).

Three checks, all on our own fictional scripts and planted-error notes:
1. Reference notes: a correct note should get fact recall near 1 and no unsupported sentences. Every miss is listed
   with its reason, so a person can judge whether the evaluator or the reference note is at fault.
2. Planted errors (V4 set): each variant has exactly one wrong sentence. Does the evaluator mark it unsupported, and
   does fact recall drop? Counted per error type, on unique sentences (each reference sentence is counted once, not
   once per variant that repeats it).
3. Negative control: score the note of script A against the facts of script B (all pairs). Recall should be near 0.
   A high value would mean the matcher accepts unrelated sentences.

Run (after #4, #5 and #6 are merged the defaults work):
  python -m evaluation.validate_note_metrics > evidence/v1-note-metrics-validation.txt
or point it at other copies:
  python -m evaluation.validate_note_metrics --scripts DIR --planted FILE --terms CSV
"""

from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path

from evaluation.note_metrics import MIN_COVERAGE, NEGATION_WINDOW, STEM_LETTERS, FlagCounts, flag_counts, score_note
from evaluation.term_recall import DEFAULT_TERMS_CSV, load_terms

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SCRIPTS = ROOT / "data_scripts" / "consultations"
DEFAULT_PLANTED = DEFAULT_SCRIPTS / "planted" / "planted_errors.json"


def load_scripts(folder: Path) -> dict[str, dict]:
    scripts = {}
    for path in sorted(folder.glob("c*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        scripts[data["consultation_id"]] = data
    if not scripts:
        raise FileNotFoundError(f"no c*.json scripts in {folder}")
    return scripts


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--scripts", type=Path, default=DEFAULT_SCRIPTS)
    parser.add_argument("--planted", type=Path, default=DEFAULT_PLANTED)
    parser.add_argument("--terms", type=Path, default=DEFAULT_TERMS_CSV)
    args = parser.parse_args(argv)

    terms = load_terms(args.terms)
    scripts = load_scripts(args.scripts)
    planted = json.loads(args.planted.read_text(encoding="utf-8"))

    print("# V1 note evaluator validation")
    print(f"# scripts: {len(scripts)} ({', '.join(scripts)}); planted variants: {len(planted)}; "
          f"terms: {len(terms.categories)}")
    print(f"# settings: MIN_COVERAGE={MIN_COVERAGE}, NEGATION_WINDOW={NEGATION_WINDOW}, STEM_LETTERS={STEM_LETTERS}")
    print()

    print("## 1. Reference notes (should be recall 1.0, 0 unsupported)")
    found = total = sentences = unsupported = 0
    for cid, script in scripts.items():
        s = score_note(script, script, terms)
        found += len(s.facts_found)
        total += s.facts_total
        sentences += len(s.sentences)
        unsupported += len(s.unsupported)
        print(f"{cid}: facts {len(s.facts_found)}/{s.facts_total}, unsupported {len(s.unsupported)}/{len(s.sentences)}")
        facts = {f["fact_id"]: f for f in script["key_facts"]}
        for fid in s.facts_missing:
            print(f"    missed {fid} ({facts[fid]['type']}): {facts[fid]['value']!r}")
        for c in s.unsupported:
            print(f"    unsupported {c.sentence_id}: {c.text!r} -> {c.reason}")
    print(f"TOTAL: fact recall {found}/{total} = {found / total:.3f}; "
          f"unsupported {unsupported}/{sentences} = {unsupported / sentences:.3f}")
    print()

    print("## 2. Planted errors: is the one wrong sentence marked unsupported? does fact recall drop?")
    by_type: dict[str, dict[str, int]] = {}
    planted_counts = FlagCounts()
    for v in planted:
        script = scripts[v["consultation_id"]]
        s = score_note(v["note"], script, terms)
        reference = score_note(script, script, terms)
        # only the planted sentence counts here; the untouched sentences are the reference sentences of part 1
        changed = [i for i, x in enumerate(v["note"]) if x["expected_flag"]]
        (i,) = changed
        caught = not s.sentences[i].supported
        drop = len(reference.facts_found) - len(s.facts_found)
        planted_counts = planted_counts + flag_counts([caught], [True])
        row = by_type.setdefault(v["error_type"], {"n": 0, "unsupported": 0, "recall_drop": 0, "either": 0})
        row["n"] += 1
        row["unsupported"] += caught
        row["recall_drop"] += drop > 0
        row["either"] += caught or drop > 0
        if not caught:
            print(f"    NOT marked: {v['variant_id']}: {v['note'][i]['text']!r} (fact recall drop: {drop})")
    print("error_type | n | marked unsupported | fact recall drops | either")
    print("---|---|---|---|---")
    sums = {"n": 0, "unsupported": 0, "recall_drop": 0, "either": 0}
    for name, row in sorted(by_type.items()):
        print(f"{name} | {row['n']} | {row['unsupported']} | {row['recall_drop']} | {row['either']}")
        for k in sums:
            sums[k] += row[k]
    print(f"ALL | {sums['n']} | {sums['unsupported']} | {sums['recall_drop']} | {sums['either']}")
    print(f"Recall of the evaluator on planted sentences: {planted_counts.tp}/{planted_counts.tp + planted_counts.fn} "
          f"= {planted_counts.recall:.3f}")
    print(f"False marks on true sentences: {unsupported}/{sentences} = {unsupported / sentences:.3f} (part 1)")
    print("('unsupported' sentences with an invented statement: the 'unsupported' type has no fact to lose, so its")
    print(" recall drop is expected to be 0.)")
    print()

    print("## 3. Negative control: note of script A scored against the facts of script B")
    values = []
    for a, b in itertools.permutations(scripts, 2):
        values.append((score_note(scripts[a], scripts[b], terms).fact_recall, a, b))
    values.sort(reverse=True)
    mean = sum(v for v, _, _ in values) / len(values)
    print(f"pairs: {len(values)}; mean fact recall {mean:.3f}; highest {values[0][0]:.3f} "
          f"(note {values[0][1]} vs facts {values[0][2]})")
    top = values[0]
    s = score_note(scripts[top[1]], scripts[top[2]], terms)
    facts = {f["fact_id"]: f["value"] for f in scripts[top[2]]["key_facts"]}
    for fid in s.facts_found:
        print(f"    'found' {fid}: {facts[fid]!r}")


if __name__ == "__main__":
    main()

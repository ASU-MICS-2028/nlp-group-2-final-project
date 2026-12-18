"""Build the data file for the results website (app/public/, PLAN I4) from our evidence files.

The website never contains a hand-typed number: every figure on it is read here from an evidence file and written
to app/public/data/results.json together with the file it came from. Re-run this after a new evidence file lands.

Run (from src/):
  python -m demo.site_data --v4 ../evidence/v4-grounding-planted.md --x3 ../evidence/x3-fact-survival-measured-mix.txt \
      --e1 ../evidence/e1-test-set-counts.md --example ../app/public/data/examples.json --v2 ../evidence/v2-fairness.md \
      --twi ../evidence/t2-t3-twi-asr.txt --out ../app/public/data/results.json
Any input can be left out; its section then shows "not measured yet" on the site.
"""

from __future__ import annotations

import argparse
import json
import re
from datetime import date
from pathlib import Path


def md_table(text: str, heading: str) -> list[dict[str, str]]:
    """Rows of the first markdown table after the line that starts with `heading` (e.g. '## All scripts')."""
    lines = text.splitlines()
    try:
        start = next(i for i, line in enumerate(lines) if line.startswith(heading))
    except StopIteration:
        raise ValueError(f"heading {heading!r} not found") from None
    table = []
    first = start if lines[start].startswith("|") else start + 1   # the heading may be the table's own header
    for line in lines[first:]:
        if line.startswith("|"):
            table.append([c.strip() for c in line.strip().strip("|").split("|")])
        elif table:
            break
    if len(table) < 3:
        raise ValueError(f"no table under {heading!r}")
    header = table[0]
    return [dict(zip(header, row)) for row in table[2:]]


def grounding(text: str) -> list[dict]:
    """V4: one row per setting, 'unverifiable counts as pass' (the system as it would be used), plus 'flag'."""
    out = []
    for row in md_table(text, "## All scripts"):
        out.append({"setting": row["setting"], "unverifiable_as": row["unverifiable counts as"],
                    "precision": float(row["precision"]), "recall": float(row["recall"]),
                    "tp": int(row["TP"]), "fp": int(row["FP"]), "fn": int(row["FN"]), "tn": int(row["TN"]),
                    "unverifiable": row["unverifiable (true / planted)"]})
    return out


def survival(text: str) -> list[dict]:
    """X3: fact survival per target WER, with its bootstrap CI ('0.7861 [0.7356, 0.8341]')."""
    out = []
    for line in text.splitlines():
        m = re.match(r"\s*(\d\.\d+)\s*\|\s*\d+\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*([\d.]+)\s*\[([\d.]+),\s*([\d.]+)\]", line)
        if not m and out and not line.strip():
            break  # first table only: later tables (e.g. the E3 mix row) are sensitivity runs
        if m:
            wer, gold, kept, value, low, high = m.groups()
            out.append({"wer": float(wer), "facts": int(gold), "still_readable": int(kept),
                        "survival": float(value), "ci_low": float(low), "ci_high": float(high)})
    if not out:
        raise ValueError("no survival rows found")
    return out


def test_set(text: str) -> dict:
    rows = [r for r in md_table(text, "| group |") if r["group"] != "**total**"]
    fingerprint = re.search(r"`([0-9a-f]{16})`", text)
    groups = [{"group": r["group"], "accents": r["accents"], "domain": r["domain"], "clips": r["clips"].strip("*"),
               "speakers": r["speakers"], "minutes": r["minutes"]} for r in rows]
    return {"groups": groups, "fingerprint": fingerprint.group(1) if fingerprint else None}


TWI_LABELS = {"t2-whisper-small": "Whisper-small, zero-shot (no Twi)",
              "t2-mms-1b-all-aka": "MMS-1b-all + Akan adapter, zero-shot",
              "t3-mms-aka-finetuned": "MMS + Akan adapter, fine-tuned (T3)"}


def twi(text: str) -> dict:
    """T2/T3: WER and CER with speaker-bootstrap CIs per model, from the summary block of evidence/t2-t3-twi-asr.txt."""
    runs = []
    pattern = (r"^(t[23]-[\w.-]+): clips (\d+), failed (\d+), speakers (\d+)\s*\n"
               r"\s*WER ([\d.]+) \[([\d.]+), ([\d.]+)\]\s+S (\d+) D (\d+) I (\d+) N (\d+)\s*\n"
               r"\s*CER ([\d.]+) \[([\d.]+), ([\d.]+)\]")
    for m in re.finditer(pattern, text, flags=re.M):
        g = m.groups()
        runs.append({"run": g[0], "model": TWI_LABELS.get(g[0], g[0]), "clips": int(g[1]), "failed": int(g[2]),
                     "speakers": int(g[3]), "wer": float(g[4]), "wer_low": float(g[5]), "wer_high": float(g[6]),
                     "s": int(g[7]), "d": int(g[8]), "i": int(g[9]), "words": int(g[10]),
                     "cer": float(g[11]), "cer_low": float(g[12]), "cer_high": float(g[13])})
    if not runs:
        raise ValueError("no Twi runs found")
    diff = re.search(r"fine-tuned minus zero-shot MMS, WER: ([+-][\d.]+) \[([+-][\d.]+), ([+-][\d.]+)\]", text)
    fingerprint = re.search(r"test-set fingerprint ([0-9a-f]{16})", text)
    return {"runs": runs, "fingerprint": fingerprint.group(1) if fingerprint else None,
            "finetune_wer_change": ({"change": float(diff.group(1)), "low": float(diff.group(2)),
                                     "high": float(diff.group(3))} if diff else None)}


FAIR_ROW = re.compile(r"^(\S[^|]*?) \| (\d+) \| (\d+) \| (\d+) \| ([\d.]+) \[([\d.]+), ([\d.]+)\]")


def fairness(text: str) -> dict:
    """V2: WER with speaker-level 95% intervals per E1 group, for each run ('### zero-shot', '### lora')."""
    runs: dict[str, list[dict]] = {}
    run = None
    for line in text.splitlines():
        if line.startswith("### "):
            name = line[4:].strip()
            run = name if name in ("zero-shot", "lora") else None
            continue
        m = FAIR_ROW.match(line)
        if run and m:
            group, clips, speakers, words, wer, low, high = m.groups()
            runs.setdefault(run, []).append({"group": group.replace(" (held out)", "").strip(), "clips": int(clips),
                                             "speakers": int(speakers), "words": int(words), "wer": float(wer),
                                             "ci_low": float(low), "ci_high": float(high)})
    if set(runs) != {"zero-shot", "lora"}:
        raise ValueError("fairness file needs a zero-shot and a lora table")
    return runs


def build(v4: Path | None, x3: Path | None, e1: Path | None, example: Path | None, v2: Path | None = None,
          twi_file: Path | None = None) -> dict:
    data: dict = {"built": date.today().isoformat(), "sources": {}}
    if v4:
        data["grounding"] = grounding(v4.read_text(encoding="utf-8"))
        data["sources"]["grounding"] = f"evidence/{v4.name}"
    if x3:
        data["survival"] = survival(x3.read_text(encoding="utf-8"))
        data["sources"]["survival"] = f"evidence/{x3.name}"
    if e1:
        data["test_set"] = test_set(e1.read_text(encoding="utf-8"))
        data["sources"]["test_set"] = f"evidence/{e1.name}"
    if v2:
        data["fairness"] = fairness(v2.read_text(encoding="utf-8"))
        data["sources"]["fairness"] = f"evidence/{v2.name}"
    if twi_file:
        data["twi"] = twi(twi_file.read_text(encoding="utf-8"))
        data["sources"]["twi"] = f"evidence/{twi_file.name}"
    if example:
        ex = json.loads(example.read_text(encoding="utf-8"))
        if not ex.get("scripts") or not ex.get("notes"):
            raise ValueError("examples need 'scripts' and 'notes'")
        data["sources"]["example"] = f"app/public/data/{example.name}"
    return data


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    for name in ("v4", "x3", "e1", "example", "v2", "twi"):
        ap.add_argument(f"--{name}", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args(argv)
    data = build(args.v4, args.x3, args.e1, args.example, args.v2, args.twi)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {args.out}: {', '.join(k for k in data if k not in ('built', 'sources'))}")


if __name__ == "__main__":
    main()

"""V4: how good is the N2 grounding check? Score it on the planted-error notes.

Input: the consultation scripts (c01.json ...) and planted_errors.json (47 notes, each the reference
note with ONE planted error: wrong dose, wrong drug, wrong finding, negation flip, or an added
unsupported sentence). The planted sentence has expected_flag true; all other sentences are true.

A true sentence appears in up to 5 variants of the same script, but its verdict does not depend on
the variant (each sentence is checked on its own), so each true sentence is counted ONCE.

Settings compared (rows of the result table):
  a            tier a only (citations exist and point at real turns)
  a+b          tiers a and b on the transcript text (what the real pipeline can do)
  a+b gloss    tiers a and b, Twi turns read through their English gloss (ORACLE translation; ablation)
  stress a+b   like a+b, but every planted unsupported sentence now cites a plausible turn (the turn
               sharing most words with it, else the turn the previous sentence cites). A real LLM can
               cite a turn for a sentence it invented, so tier a alone would miss it.
  stress gloss the same with the oracle gloss

Policies for "unverifiable" (Twi evidence the checker cannot read): count it as a flag, or as a pass.

MIN_COVERAGE is chosen on c01-c05 only (stress a+b, unverifiable = pass, best F1, ties -> lower
threshold), then the same value is used for every row; c06-c10 is reported separately.

Run:
  python -m evaluation.run_v4 <scripts_dir> <planted_errors.json> --terms <medical_terms.csv> --out evidence/v4-grounding-planted.md
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from notes.grounding import check_note, content_stems, load_drugs, tokens

DEV = {f"c{i:02d}" for i in range(1, 6)}
THRESHOLDS = (0.0, 0.1, 0.2, 0.25, 0.34, 0.4, 0.5)
ERROR_TYPES = ("wrong_dose", "wrong_drug", "wrong_finding", "negation_flip", "unsupported")


def fake_citation(sentence: dict, previous: dict | None, turns: list[dict]) -> list[int]:
    """The turn an LLM would plausibly cite for an invented sentence."""
    want = content_stems(tokens(sentence["text"]))
    best, best_overlap = None, 0
    for t in turns:
        text = t["text"] if t.get("language") == "en" else t.get("gloss_en", t["text"])
        overlap = len(want & content_stems(tokens(text)))
        if overlap > best_overlap:
            best, best_overlap = t["turn_id"], overlap
    if best is not None:
        return [best]
    return list(previous["supported_by"]) if previous else [turns[0]["turn_id"]]


def with_fake_citations(variant: dict, turns: list[dict]) -> list[dict]:
    note = [dict(s) for s in variant["note"]]
    for i, s in enumerate(note):
        if s["expected_flag"] and not s["supported_by"]:
            s["supported_by"] = fake_citation(s, note[i - 1] if i else None, turns)
    return note


def run_setting(planted, scripts, *, tiers, gloss, stress, drugs, min_coverage, only=None):
    """Return (positives, negatives): lists of (variant_or_script, error_type, sentence, verdict)."""
    positives, negatives, seen = [], [], set()
    for p in planted:
        cid = p["consultation_id"]
        if only is not None and cid not in only:
            continue
        turns = scripts[cid]["turns"]
        note = with_fake_citations(p, turns) if stress else p["note"]
        for s, v in zip(note, check_note(note, turns, tiers=tiers, drugs=drugs, use_gloss=gloss,
                                         min_coverage=min_coverage)):
            if s["expected_flag"]:
                positives.append((p["variant_id"], p["error_type"], s, v))
            elif (cid, s["id"]) not in seen:
                seen.add((cid, s["id"]))
                negatives.append((cid, None, s, v))
    return positives, negatives


def score(positives, negatives, unverifiable_is_flag: bool) -> dict:
    def is_flag(v):
        return v.verdict == "flagged" or (unverifiable_is_flag and v.verdict == "unverifiable")
    tp = sum(is_flag(v) for *_, v in positives)
    fp = sum(is_flag(v) for *_, v in negatives)
    fn, tn = len(positives) - tp, len(negatives) - fp
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    by_type = Counter(e for _, e, _, v in positives if is_flag(v))
    total_type = Counter(e for _, e, _, _ in positives)
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn, "precision": precision, "recall": recall, "f1": f1,
            "by_type": {e: (by_type[e], total_type[e]) for e in ERROR_TYPES if total_type[e]}}


SETTINGS = (("a", "a", False, False), ("a+b", "ab", False, False), ("a+b gloss", "ab", True, False),
            ("stress a+b", "ab", False, True), ("stress gloss", "ab", True, True))


def choose_threshold(planted, scripts, drugs) -> tuple[float, list[str]]:
    lines, best = [], None
    for th in THRESHOLDS:
        pos, neg = run_setting(planted, scripts, tiers="ab", gloss=False, stress=True, drugs=drugs,
                               min_coverage=th, only=DEV)
        r = score(pos, neg, unverifiable_is_flag=False)
        lines.append(f"| {th:.2f} | {r['tp']} | {r['fp']} | {r['fn']} | {r['precision']:.3f} | {r['recall']:.3f} | {r['f1']:.3f} |")
        if best is None or r["f1"] > best[1] + 1e-12:
            best = (th, r["f1"])
    return best[0], lines


def how_to_report(planted, scripts, drugs, th) -> list[str]:
    """Reading rules agreed in review on PR #14 (Nana, 2026-12-16), with the numbers filled in from this run."""
    def run(tiers, gloss, stress):
        return run_setting(planted, scripts, tiers=tiers, gloss=gloss, stress=stress, drugs=drugs, min_coverage=th)

    pos_a, neg_a = run("a", False, False)
    empty = sum(1 for p in planted for s in p["note"] if s["expected_flag"] and not s["supported_by"])
    caught_a = score(pos_a, neg_a, False)["tp"]
    pos_s, neg_s = run("ab", False, True)
    s_pass, s_flag = score(pos_s, neg_s, False), score(pos_s, neg_s, True)
    unv_true = sum(v.verdict == "unverifiable" for *_, v in neg_s)

    def twi_cited(cid, s):
        langs = {t["turn_id"]: t.get("language") for t in scripts[cid]["turns"]}
        return any(langs.get(t) in ("tw", "mixed") for t in s["supported_by"])

    pos_ab, _ = run("ab", False, False)
    pos_gl, _ = run("ab", True, False)
    flips = [(w, s, v) for w, e, s, v in pos_ab if e == "negation_flip"]
    missed = [(w, s) for w, s, v in flips if v.verdict != "flagged"]
    missed_twi = sum(twi_cited(w.split("-")[0], s) for w, s in missed)
    gloss_caught = sum(v.verdict == "flagged" for w, e, s, v in pos_gl if e == "negation_flip")
    return ["## How to report these numbers (agreed in review on PR #14)", "",
            f"- **Tier a is an artefact of the planted set, not a skill.** Tier a catches {caught_a} of {len(planted)} "
            f"planted errors; {empty} planted sentences have no citation at all (`supported_by: []`), and those are "
            "the ones it catches. N1's prompt makes every sentence cite a turn, so invented sentences in real notes will carry citations.",
            f"- **Headline = the stress setting** (every invented sentence gets a plausible citation, as an LLM would "
            f"give it): a+b recall {s_pass['recall']:.3f}, precision {s_pass['precision']:.3f} when unverifiable "
            f"counts as pass. Report the other row too: with unverifiable = flag, precision is "
            f"{s_flag['precision']:.3f}.",
            f"- **Unverifiable hides part of the note:** {unv_true} of {len(neg_s)} true sentences "
            f"({unv_true / len(neg_s):.0%}) get no verdict because the turn they cite is Twi. A doctor would see "
            "that share of the note as \"can't check\".",
            f"- **This is a fairness result, not only a limitation:** {len(missed)} of {len(flips)} negation flips are "
            f"missed in a+b, {missed_twi} of those {len(missed)} cite Twi or mixed turns, and the gloss ablation "
            f"catches {gloss_caught} of {len(flips)}. The safety check is weakest exactly for Twi-speaking patients; "
            "this belongs in the ethics section (V5/R4).", ""]


def build(scripts_dir: Path, planted_path: Path, terms_path: Path) -> str:
    planted = json.loads(planted_path.read_text(encoding="utf-8"))
    ids = sorted({p["consultation_id"] for p in planted})
    scripts = {cid: json.loads((scripts_dir / f"{cid}.json").read_text(encoding="utf-8")) for cid in ids}
    drugs = load_drugs(terms_path)
    th, th_lines = choose_threshold(planted, scripts, drugs)

    out = ["# V4: grounding check (N2) on the planted-error notes", "",
           f"Scripts: {', '.join(ids)} ({len(planted)} planted notes). Drug words: {len(drugs)} from {terms_path.name}.",
           "Command: `python -m evaluation.run_v4 <scripts_dir> <planted_errors.json> --terms <terms.csv> --out <this file>`",
           "Transcripts are the script text (perfect transcripts), not ASR output.", "",
           "## Coverage threshold, chosen on c01-c05 only (stress a+b, unverifiable = pass)", "",
           "| MIN_COVERAGE | TP | FP | FN | precision | recall | F1 |", "|---|---|---|---|---|---|---|",
           *th_lines, "", f"Chosen: **{th:.2f}** (best F1; ties go to the lower threshold).", ""]

    for title, only in (("All scripts", None), ("Dev c01-c05 (threshold chosen here)", DEV),
                        ("Test c06-c10", set(ids) - DEV)):
        out += [f"## {title}", "",
                "| setting | unverifiable counts as | TP | FP | FN | TN | precision | recall | F1 | unverifiable (true / planted) |",
                "|---|---|---|---|---|---|---|---|---|---|"]
        for name, tiers, gloss, stress in SETTINGS:
            pos, neg = run_setting(planted, scripts, tiers=tiers, gloss=gloss, stress=stress, drugs=drugs,
                                   min_coverage=th, only=only)
            unv = f"{sum(v.verdict == 'unverifiable' for *_, v in neg)} / {sum(v.verdict == 'unverifiable' for *_, v in pos)}"
            for policy in (True, False):
                r = score(pos, neg, policy)
                out.append(f"| {name} | {'flag' if policy else 'pass'} | {r['tp']} | {r['fp']} | {r['fn']} | {r['tn']} | "
                           f"{r['precision']:.3f} | {r['recall']:.3f} | {r['f1']:.3f} | {unv} |")
        out.append("")

    out += ["## Recall by error type (all scripts, unverifiable = pass)", "",
            "| setting | " + " | ".join(ERROR_TYPES) + " |", "|---" * (len(ERROR_TYPES) + 1) + "|"]
    present = {p["error_type"] for p in planted}
    for name, tiers, gloss, stress in SETTINGS:
        pos, neg = run_setting(planted, scripts, tiers=tiers, gloss=gloss, stress=stress, drugs=drugs, min_coverage=th)
        r = score(pos, neg, False)
        out.append(f"| {name} | " + " | ".join(f"{r['by_type'][e][0]}/{r['by_type'][e][1]}" if e in present else "-" for e in ERROR_TYPES) + " |")
    out.append("")

    out += how_to_report(planted, scripts, drugs, th)

    for name, tiers, gloss, stress in (("a+b", "ab", False, False), ("a+b gloss", "ab", True, False),
                                       ("stress a+b", "ab", False, True)):
        pos, neg = run_setting(planted, scripts, tiers=tiers, gloss=gloss, stress=stress, drugs=drugs, min_coverage=th)
        out += [f"## Every miss and false flag: {name}", "", "| kind | where | sentence | cites | verdict | reasons |",
                "|---|---|---|---|---|---|"]
        for where, _, s, v in pos:
            if v.verdict != "flagged":
                out.append(f"| missed planted | {where} | {s['text']} | {s['supported_by']} | {v.verdict} | {'; '.join(v.reasons)} |")
        for where, _, s, v in neg:
            if v.verdict == "flagged":
                out.append(f"| false flag | {where} {s['id']} | {s['text']} | {s['supported_by']} | flagged | {'; '.join(v.reasons)} |")
        out.append("")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("scripts_dir", type=Path)
    ap.add_argument("planted", type=Path)
    ap.add_argument("--terms", type=Path, required=True, help="medical term list CSV (term,category,source)")
    ap.add_argument("--out", type=Path)
    args = ap.parse_args(argv)
    text = build(args.scripts_dir, args.planted, args.terms)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()

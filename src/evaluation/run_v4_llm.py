"""V4b: two LLM experiments on the N2 grounding check, on the same 47 planted notes and 84 true sentences as V4.

1. Machine gloss (realistic Twi fix). V4 left 26 of 84 true sentences "unverifiable" because they cite Twi turns.
   The oracle row in V4 used the scripts' hand-written English glosses, which the real pipeline does not have.
   Here Gemini translates every Twi/mixed turn to English (one call per script, the whole conversation as context),
   the machine gloss replaces `gloss_en`, and the SAME rule checker runs with use_gloss=True. This is the realistic
   number to put next to the oracle (evidence/v4-grounding-planted.md).

2. LLM-as-judge baseline. Gemini reads the transcript (Twi as spoken, no glosses: what the real pipeline has) and
   the note, and says "supported" or "unsupported" for every sentence. It ignores citations, so it has no "stress"
   variant: it cannot be fooled by a fake citation, but it can be fooled by its own reading. One call per planted
   note (47 calls). A true sentence appears in up to 5 notes of the same script; as in V4 it is counted ONCE (its
   verdict in the first note it appears in). How often the judge changed its mind on the same true sentence across
   notes is reported as a consistency number.

Model answers are saved first (evidence/v4-llm/*.json), scoring reads only those files, so the scoring can be re-run
without a key and anyone can see exactly what the model said.

Run (from src/, GEMINI_API_KEY in the environment, never in code or chat):
  python -m evaluation.run_v4_llm call ../data_scripts/consultations ../data_scripts/consultations/planted/planted_errors.json \
      --model gemini-4-hydrogen --out-dir ../evidence/v4-llm
  python -m evaluation.run_v4_llm score ../data_scripts/consultations ../data_scripts/consultations/planted/planted_errors.json \
      --terms evaluation/medical_terms.csv --llm-dir ../evidence/v4-llm --out ../evidence/v4-llm-grounding.md
"""

from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path

from evaluation.run_v4 import ERROR_TYPES, run_setting, score
from notes.generate import GeminiBackend, NoteParseError, _json_block

GLOSS_PROMPT = """You translate a doctor-patient consultation from a Ghanaian clinic into English.
Some turns are in Twi (Asante Twi) or a mix of Twi and English. Translate ONLY the turns listed under "Translate".
Translate faithfully and literally: keep every number, drug name, dose, body part, time and every "no"/"not".
Do not add anything that is not said. Use the other turns only as context.

Answer with JSON only: {{"glosses": [{{"turn_id": <int>, "english": "<translation>"}}, ...]}}

Conversation:
{conversation}

Translate turns: {ids}
"""

JUDGE_PROMPT = """You check a clinical note against the consultation it was written from.
The doctor speaks English; the patient speaks Twi, English or a mix. The transcript below is exactly what was said.

For EVERY note sentence decide:
  "supported"   everything the sentence states (findings, numbers, doses, drugs, durations, yes/no) was said in
                the transcript, in English or in Twi.
  "unsupported" any part of it was not said, or the transcript says something different (other number, other drug,
                the opposite: "no fever" vs "fever").
Advice and plans count as supported only if the doctor said them.

Answer with JSON only: {{"verdicts": [{{"id": "<sentence id>", "verdict": "supported" or "unsupported",
"reason": "<at most 15 words>"}}, ...]}}  One entry per sentence, same ids, same order.

Transcript:
{transcript}

Note:
{note}
"""


def transcript_lines(turns: list[dict]) -> str:
    """The transcript as spoken. Never the scripts' gloss_en: that is the oracle we do not have."""
    return "\n".join(f"[{t['turn_id']}] {t['speaker']} ({t.get('language', 'en')}): {t['text']}" for t in turns)


def twi_turn_ids(turns: list[dict]) -> list[int]:
    return [t["turn_id"] for t in turns if t.get("language", "en") != "en"]


def gloss_prompt(turns: list[dict]) -> str:
    return GLOSS_PROMPT.format(conversation=transcript_lines(turns), ids=", ".join(map(str, twi_turn_ids(turns))))


def judge_prompt(turns: list[dict], note: list[dict]) -> str:
    lines = "\n".join(f"{s['id']} ({s.get('section', '')}): {s['text']}" for s in note)
    return JUDGE_PROMPT.format(transcript=transcript_lines(turns), note=lines)


def parse_glosses(raw: str, wanted: list[int]) -> tuple[dict[int, str], list[str]]:
    """turn_id -> English. Problems (missing or extra turns) are returned, not raised: a missing gloss leaves that
    turn unreadable, exactly as without a gloss."""
    data = _json_block(raw)
    got = {int(g["turn_id"]): str(g["english"]).strip() for g in data.get("glosses", []) if str(g.get("english", "")).strip()}
    problems = [f"no gloss for turn {t}" for t in wanted if t not in got]
    problems += [f"gloss for a turn not asked: {t}" for t in got if t not in wanted]
    return {t: g for t, g in got.items() if t in wanted}, problems


def parse_verdicts(raw: str, ids: list[str]) -> tuple[dict[str, dict], list[str]]:
    """sentence id -> {"verdict", "reason"}. A missing or unknown verdict counts as "unsupported" (fail safe), and
    is listed as a problem so it is visible in the evidence file."""
    data = _json_block(raw)
    got = {str(v.get("id")): v for v in data.get("verdicts", [])}
    out, problems = {}, []
    for sid in ids:
        v = got.get(sid)
        verdict = str((v or {}).get("verdict", "")).strip().lower()
        if verdict not in ("supported", "unsupported"):
            problems.append(f"{sid}: no valid verdict ({verdict or 'missing'}), counted as unsupported")
            verdict = "unsupported"
        out[sid] = {"verdict": verdict, "reason": str((v or {}).get("reason", ""))}
    return out, problems


def with_machine_gloss(scripts: dict[str, dict], glosses: dict[str, dict[int, str]]) -> dict[str, dict]:
    """Copies of the scripts where gloss_en is the machine gloss. A Twi turn with no machine gloss loses gloss_en,
    so the checker treats it as unreadable (it never falls back to the oracle)."""
    out = {}
    for cid, script in scripts.items():
        s = copy.deepcopy(script)
        for t in s["turns"]:
            if t.get("language", "en") == "en":
                continue
            g = glosses.get(cid, {}).get(t["turn_id"])
            if g:
                t["gloss_en"] = g
            else:
                t.pop("gloss_en", None)
        out[cid] = s
    return out


# ---- step 1: call the model and save every answer ----
def call(scripts_dir: Path, planted_path: Path, backend, out_dir: Path) -> None:
    planted = json.loads(planted_path.read_text(encoding="utf-8"))
    ids = sorted({p["consultation_id"] for p in planted})
    scripts = {cid: json.loads((scripts_dir / f"{cid}.json").read_text(encoding="utf-8")) for cid in ids}
    out_dir.mkdir(parents=True, exist_ok=True)
    meta = {"backend": backend.name, "model": backend.model, "temperature": 0}

    gloss_path = out_dir / "glosses.json"
    glosses = json.loads(gloss_path.read_text(encoding="utf-8")) if gloss_path.exists() else {}
    for cid in ids:
        if cid in glosses.get("scripts", {}):
            continue    # resumable: a saved answer is never asked again
        turns = scripts[cid]["turns"]
        raw = backend.complete(gloss_prompt(turns))
        try:
            got, problems = parse_glosses(raw, twi_turn_ids(turns))
        except (NoteParseError, ValueError, KeyError, TypeError, AttributeError) as exc:
            got, problems = {}, [f"parse failed: {exc}"]
        glosses.setdefault("meta", meta)
        glosses.setdefault("scripts", {})[cid] = {"glosses": {str(k): v for k, v in got.items()},
                                                  "problems": problems, "raw_answer": raw}
        gloss_path.write_text(json.dumps(glosses, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"gloss {cid}: {len(got)} turns, {len(problems)} problem(s)", file=sys.stderr)

    judge_path = out_dir / "judge.json"
    judge = json.loads(judge_path.read_text(encoding="utf-8")) if judge_path.exists() else {}
    for p in planted:
        vid = p["variant_id"]
        if vid in judge.get("notes", {}):
            continue
        raw = backend.complete(judge_prompt(scripts[p["consultation_id"]]["turns"], p["note"]))
        sids = [s["id"] for s in p["note"]]
        try:
            verdicts, problems = parse_verdicts(raw, sids)
        except (NoteParseError, ValueError, KeyError, TypeError, AttributeError) as exc:
            verdicts = {sid: {"verdict": "unsupported", "reason": ""} for sid in sids}
            problems = [f"parse failed, every sentence counted as unsupported: {exc}"]
        judge.setdefault("meta", meta)
        judge.setdefault("notes", {})[vid] = {"verdicts": verdicts, "problems": problems, "raw_answer": raw}
        judge_path.write_text(json.dumps(judge, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"judge {vid}: {len(problems)} problem(s)", file=sys.stderr)


# ---- step 2: score from the saved answers only ----
class _V:
    """Minimal verdict object so run_v4.score() can score the judge the same way as the rule checker."""
    def __init__(self, flagged: bool):
        self.verdict = "flagged" if flagged else "supported"


def judge_sets(planted: list[dict], judge: dict) -> tuple[list, list, int, int]:
    """Positives = every planted sentence. Negatives = each true sentence ONCE (its first note), as in V4.
    Also counts how often a repeated true sentence got a different answer than its first one."""
    positives, negatives, first, changed, repeats = [], [], {}, 0, 0
    for p in planted:
        cid, answers = p["consultation_id"], judge["notes"][p["variant_id"]]["verdicts"]
        for s in p["note"]:
            flagged = answers[s["id"]]["verdict"] == "unsupported"
            if s["expected_flag"]:
                positives.append((p["variant_id"], p["error_type"], s, _V(flagged)))
            elif (cid, s["id"]) not in first:
                first[(cid, s["id"])] = (p["variant_id"], flagged)
                negatives.append((p["variant_id"], None, s, _V(flagged)))
            else:
                repeats += 1
                changed += first[(cid, s["id"])][1] != flagged
    return positives, negatives, changed, repeats


def row(name: str, r: dict, unv: str = "-") -> str:
    return (f"| {name} | {r['tp']} | {r['fp']} | {r['fn']} | {r['tn']} | {r['precision']:.3f} | {r['recall']:.3f} | "
            f"{r['f1']:.3f} | {unv} |")


def build(scripts_dir: Path, planted_path: Path, terms_path: Path, llm_dir: Path, min_coverage: float = 0.10) -> str:
    from notes.grounding import load_drugs

    planted = json.loads(planted_path.read_text(encoding="utf-8"))
    ids = sorted({p["consultation_id"] for p in planted})
    scripts = {cid: json.loads((scripts_dir / f"{cid}.json").read_text(encoding="utf-8")) for cid in ids}
    drugs = load_drugs(terms_path)
    glosses = json.loads((llm_dir / "glosses.json").read_text(encoding="utf-8"))
    judge = json.loads((llm_dir / "judge.json").read_text(encoding="utf-8"))
    machine = with_machine_gloss(scripts, {cid: {int(k): v for k, v in g["glosses"].items()}
                                           for cid, g in glosses["scripts"].items()})

    def rule(scr, gloss, stress):
        return run_setting(planted, scr, tiers="ab", gloss=gloss, stress=stress, drugs=drugs, min_coverage=min_coverage)

    settings = [("rule a+b, no gloss (V4)", rule(scripts, False, False)),
                ("rule a+b, machine gloss (new)", rule(machine, True, False)),
                ("rule a+b, oracle gloss (V4 upper bound)", rule(scripts, True, False)),
                ("stress rule a+b, no gloss (V4 headline)", rule(scripts, False, True)),
                ("stress rule a+b, machine gloss (new)", rule(machine, True, True)),
                ("stress rule a+b, oracle gloss", rule(scripts, True, True))]
    jpos, jneg, changed, repeats = judge_sets(planted, judge)

    n_twi = sum(len(twi_turn_ids(s["turns"])) for s in scripts.values())
    n_gl = sum(len(g["glosses"]) for g in glosses["scripts"].values())
    gl_problems = [f"{cid}: {p}" for cid, g in glosses["scripts"].items() for p in g["problems"]]
    j_problems = [f"{vid}: {p}" for vid, n in judge["notes"].items() for p in n["problems"]]

    out = ["# V4b: machine gloss for Twi turns, and LLM-as-judge baseline", "",
           f"Model: `{glosses['meta']['model']}` (gloss) and `{judge['meta']['model']}` (judge), temperature 0. "
           f"Same {len(planted)} planted notes and {len(jneg)} true sentences as evidence/v4-grounding-planted.md; "
           f"MIN_COVERAGE {min_coverage:.2f} (chosen in V4 on c01-c05, not re-tuned). Perfect transcripts (script text).",
           f"Machine glosses: {n_gl} of {n_twi} Twi/mixed turns. Raw model answers: evidence/v4-llm/glosses.json, judge.json.",
           "Command: `python -m evaluation.run_v4_llm score <scripts_dir> <planted_errors.json> --terms <csv> --llm-dir <dir>`", "",
           "## Results (unverifiable counts as pass)", "",
           "| setting | TP | FP | FN | TN | precision | recall | F1 | unverifiable (true / planted) |",
           "|---|---|---|---|---|---|---|---|---|"]
    for name, (pos, neg) in settings:
        unv = f"{sum(v.verdict == 'unverifiable' for *_, v in neg)} / {sum(v.verdict == 'unverifiable' for *_, v in pos)}"
        out.append(row(name, score(pos, neg, False), unv))
    out.append(row("LLM-as-judge (whole transcript, citations ignored)", score(jpos, jneg, False)))
    out += ["", "The judge has no stress row: it ignores citations, so a fake citation cannot change its answer.",
            "Compare it with the stress rows (an LLM note cites a turn for every sentence, even an invented one).", "",
            f"Judge consistency: the same true sentence is judged again in later notes of its script {repeats} times; "
            f"the judge gave a different answer than its first one {changed} times.", "",
            "## Recall by error type (unverifiable = pass)", "",
            "| setting | " + " | ".join(ERROR_TYPES) + " |", "|---" * (len(ERROR_TYPES) + 1) + "|"]
    for name, (pos, neg) in settings + [("LLM-as-judge", (jpos, jneg))]:
        bt = score(pos, neg, False)["by_type"]
        out.append(f"| {name} | " + " | ".join(f"{bt[e][0]}/{bt[e][1]}" if e in bt else "-" for e in ERROR_TYPES) + " |")
    out += ["", "## What this does not show", "",
            "- Perfect transcripts only (script text): neither the gloss nor the judge was run on ASR-damaged transcripts "
            "or on the 220 generated notes, where V3 found every sampled N2 flag was a garbled true sentence.",
            f"- {len(jpos)} planted errors is a small set: catching all of them still allows a true miss rate of up to "
            f"about 3/{len(jpos)} = {3 / len(jpos):.3f} (rule of three, 95%).",
            "- One model, one run, temperature 0. The judge saw each note once; the consistency count above is the only "
            "repeat measurement. The same model family (Gemini) wrote no note here: the notes are the planted reference notes.",
            "- The machine gloss is checked only against the scripts' own English glosses (written with the scripts, "
            "Twi checked by a team member), not by an independent Twi speaker.",
            "- Cost: the gloss is 1 call per consultation; the judge is 1 call per note. N2 makes no calls."]
    out += ["", "## Problems in the model answers", ""] + [f"- {p}" for p in gl_problems + j_problems] + \
           (["- none"] if not gl_problems + j_problems else []) + [""]

    out += ["## Machine gloss vs oracle gloss, every Twi turn", "", "| turn | Twi (as spoken) | oracle gloss | machine gloss |",
            "|---|---|---|---|"]
    for cid in ids:
        for t in scripts[cid]["turns"]:
            if t.get("language", "en") != "en":
                mg = glosses["scripts"].get(cid, {}).get("glosses", {}).get(str(t["turn_id"]), "(none)")
                out.append(f"| {cid} {t['turn_id']} | {t['text']} | {t.get('gloss_en', '')} | {mg} |")
    out.append("")

    for name, (pos, neg) in (settings[4], ("LLM-as-judge", (jpos, jneg))):
        out += [f"## Every miss and false flag: {name}", "", "| kind | where | sentence | why |", "|---|---|---|---|"]
        for where, _, s, v in pos:
            if v.verdict != "flagged":
                why = judge["notes"][where]["verdicts"][s["id"]]["reason"] if name == "LLM-as-judge" else "; ".join(getattr(v, "reasons", []))
                out.append(f"| missed planted | {where} | {s['text']} | {why} |")
        for where, _, s, v in neg:
            if v.verdict == "flagged":
                why = judge["notes"][where]["verdicts"][s["id"]]["reason"] if name == "LLM-as-judge" else "; ".join(v.reasons)
                out.append(f"| false flag | {where} {s['id']} | {s['text']} | {why} |")
        out.append("")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("step", choices=["call", "score"])
    ap.add_argument("scripts_dir", type=Path)
    ap.add_argument("planted", type=Path)
    ap.add_argument("--model", help="exact Gemini model id (ADR-12)")
    ap.add_argument("--out-dir", type=Path, help="call: where the model answers are saved")
    ap.add_argument("--terms", type=Path, help="score: medical term list CSV")
    ap.add_argument("--llm-dir", type=Path, help="score: folder with glosses.json and judge.json")
    ap.add_argument("--out", type=Path)
    args = ap.parse_args(argv)
    if args.step == "call":
        if not (args.model and args.out_dir):
            ap.error("call needs --model and --out-dir")
        call(args.scripts_dir, args.planted, GeminiBackend(args.model), args.out_dir)
        return
    if not (args.terms and args.llm_dir):
        ap.error("score needs --terms and --llm-dir")
    text = build(args.scripts_dir, args.planted, args.terms, args.llm_dir)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()

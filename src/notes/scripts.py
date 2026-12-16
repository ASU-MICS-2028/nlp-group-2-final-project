"""Load and check our fictional consultation scripts (PLAN N3).

Format: data_scripts/README.md. Example: data_scripts/consultations/c01.json.

`check_script` never raises on a bad script. It returns a list of problems in plain English,
so a teammate can fix their file. An empty list means the script is fine.

Run on the whole folder:
    python -m notes.scripts data_scripts/consultations
(from the repo root, with `src` on the path, e.g. `set PYTHONPATH=src` / `export PYTHONPATH=src`)
"""

import json
import sys
from pathlib import Path

SPEAKERS = {"doctor", "patient"}
LANGUAGES = {"en", "tw", "mixed"}
SECTIONS = {"subjective", "objective", "assessment", "plan"}
FACT_TYPES = {"symptom", "history", "finding", "diagnosis", "drug", "dose", "plan"}
REQUIRED = ["consultation_id", "fictional", "turns", "reference_note", "key_facts", "traps"]


def load_script(path: str | Path) -> tuple[dict | None, list[str]]:
    """Read one script file. Returns (data, problems); data is None if the file cannot be read."""
    path = Path(path)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None, [f"{path.name}: file not found"]
    except json.JSONDecodeError as err:
        return None, [f"{path.name}: not valid JSON (line {err.lineno}): {err.msg}"]
    if not isinstance(data, dict):
        return None, [f"{path.name}: the file must hold one JSON object {{...}}"]
    problems = check_script(data)
    if data.get("consultation_id") != path.stem:
        problems.append(f"consultation_id {data.get('consultation_id')!r} does not match the file name {path.stem!r}")
    return data, [f"{path.name}: {p}" for p in problems]


def check_script(data: dict) -> list[str]:
    """Return every problem found in one script (empty list = fine)."""
    missing = [key for key in REQUIRED if key not in data]
    if missing:
        return [f"missing field(s): {', '.join(missing)}"]

    problems = []
    if data["fictional"] is not True:
        problems.append("'fictional' must be true: we only use invented consultations")
    turn_ids, turn_problems = check_turns(data["turns"])
    problems += turn_problems
    problems += check_note(data["reference_note"], turn_ids)
    problems += check_facts(data["key_facts"], turn_ids)
    if not isinstance(data["traps"], list) or not data["traps"]:
        problems.append("add at least one trap (see data_scripts/README.md)")
    return problems


def is_whole_number(value) -> bool:
    """True for 3, False for "3", 3.0, True or [3] (JSON slips we want to report, not crash on)."""
    return isinstance(value, int) and not isinstance(value, bool)


def one_of(value, allowed: set) -> bool:
    """Safe membership test: a list or dict typed by mistake is reported, never raises."""
    return isinstance(value, str) and value in allowed


def label(item: dict, key: str, fallback: str) -> tuple[str, str | None]:
    """The name to use in messages (e.g. "s3"), plus a problem if the id is not text."""
    value = item.get(key, fallback)
    if isinstance(value, str) and value.strip():
        return value, None
    return fallback, f"{fallback}: {key} must be text, got {value!r}"


def check_turns(turns: list) -> tuple[set, list[str]]:
    if not isinstance(turns, list) or not turns:
        return set(), ["'turns' must be a non-empty list"]
    problems, seen = [], set()
    for n, turn in enumerate(turns, start=1):
        where = f"turn #{n}"
        if not isinstance(turn, dict):
            problems.append(f"{where}: must be an object {{...}}, got {turn!r}")
            continue
        tid = turn.get("turn_id")
        if not is_whole_number(tid):
            problems.append(f"{where}: turn_id must be a whole number, got {tid!r}")
        elif tid in seen:
            problems.append(f"{where}: turn_id {tid} is used twice")
        else:
            seen.add(tid)
        if not one_of(turn.get("speaker"), SPEAKERS):
            problems.append(f"{where}: speaker must be one of {sorted(SPEAKERS)}, got {turn.get('speaker')!r}")
        language = turn.get("language")
        if not one_of(language, LANGUAGES):
            problems.append(f"{where}: language must be one of {sorted(LANGUAGES)}, got {language!r}")
        if not str(turn.get("text", "")).strip():
            problems.append(f"{where}: text is empty")
        if one_of(language, {"tw", "mixed"}) and not str(turn.get("gloss_en", "")).strip():
            problems.append(f"{where}: Twi or mixed turns need a gloss_en (English meaning)")
    return seen, problems


def check_note(sentences: list, turn_ids: set) -> list[str]:
    if not isinstance(sentences, list) or not sentences:
        return ["'reference_note' must be a non-empty list of sentences"]
    problems, seen = [], set()
    for n, sentence in enumerate(sentences, start=1):
        if not isinstance(sentence, dict):
            problems.append(f"sentence #{n}: must be an object {{...}}, got {sentence!r}")
            continue
        sid, id_problem = label(sentence, "id", f"sentence #{n}")
        if id_problem:
            problems.append(id_problem)
        elif sid in seen:
            problems.append(f"{sid}: sentence id used twice")
        seen.add(sid)
        if not one_of(sentence.get("section"), SECTIONS):
            problems.append(f"{sid}: section must be one of {sorted(SECTIONS)}, got {sentence.get('section')!r}")
        if not str(sentence.get("text", "")).strip():
            problems.append(f"{sid}: text is empty")
        support = sentence.get("supported_by")
        if not isinstance(support, list) or not support:
            problems.append(f"{sid}: supported_by must list at least one turn_id")
            continue
        not_numbers = [t for t in support if not is_whole_number(t)]
        if not_numbers:
            problems.append(f"{sid}: supported_by must hold whole numbers, got {not_numbers!r}")
        unknown = [t for t in support if is_whole_number(t) and t not in turn_ids]
        if unknown:
            problems.append(f"{sid}: supported_by points to turn(s) that do not exist: {unknown}")
    return problems


def check_facts(facts: list, turn_ids: set) -> list[str]:
    if not isinstance(facts, list) or not facts:
        return ["'key_facts' must be a non-empty list"]
    problems, seen = [], set()
    for n, fact in enumerate(facts, start=1):
        if not isinstance(fact, dict):
            problems.append(f"fact #{n}: must be an object {{...}}, got {fact!r}")
            continue
        fid, id_problem = label(fact, "fact_id", f"fact #{n}")
        if id_problem:
            problems.append(id_problem)
        elif fid in seen:
            problems.append(f"{fid}: fact_id used twice")
        seen.add(fid)
        if not one_of(fact.get("type"), FACT_TYPES):
            problems.append(f"{fid}: type must be one of {sorted(FACT_TYPES)}, got {fact.get('type')!r}")
        if not str(fact.get("value", "")).strip():
            problems.append(f"{fid}: value is empty")
        tid = fact.get("turn_id")
        if not is_whole_number(tid):
            problems.append(f"{fid}: turn_id must be a whole number, got {tid!r}")
        elif tid not in turn_ids:
            problems.append(f"{fid}: turn_id {tid} does not exist")
    return problems


def main(argv: list[str] | None = None) -> int:
    """Check every .json script in a folder (or the files given). Exit code 1 if any problem."""
    args = sys.argv[1:] if argv is None else argv
    target = Path(args[0]) if args else Path("data_scripts/consultations")
    paths = sorted(target.glob("*.json")) if target.is_dir() else [Path(a) for a in args]
    if not paths:
        print(f"no .json scripts found in {target}")
        return 1
    all_problems = []
    for path in paths:
        _, problems = load_script(path)
        all_problems += problems
        print(f"{path.name}: {'ok' if not problems else f'{len(problems)} problem(s)'}")
    for problem in all_problems:
        print("  -", problem)
    print(f"{len(paths)} script(s) checked, {len(all_problems)} problem(s)")
    return 1 if all_problems else 0


if __name__ == "__main__":
    raise SystemExit(main())

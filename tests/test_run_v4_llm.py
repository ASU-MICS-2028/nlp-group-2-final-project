"""Tests for V4b (src/evaluation/run_v4_llm.py): machine gloss + LLM-as-judge, with a fake model (no key, no network)."""

import json

from evaluation.run_v4_llm import (build, call, judge_prompt, parse_glosses, parse_verdicts, transcript_lines,
                                   with_machine_gloss)

SCRIPT = {"consultation_id": "c01", "turns": [
    {"turn_id": 1, "speaker": "doctor", "language": "en", "text": "Do you have a cough?"},
    {"turn_id": 2, "speaker": "patient", "language": "tw", "text": "Mewɔ ɛwa nnansa.", "gloss_en": "I have had a cough for three days."},
    {"turn_id": 3, "speaker": "doctor", "language": "en", "text": "Take paracetamol 1 g every eight hours."}]}
TRUE = [{"id": "s1", "section": "subjective", "text": "Cough for 3 days.", "supported_by": [2], "expected_flag": False},
        {"id": "s2", "section": "plan", "text": "Paracetamol 1 g every 8 hours.", "supported_by": [3], "expected_flag": False}]
PLANTED = [
    {"variant_id": "c01-wrong_dose", "consultation_id": "c01", "error_type": "wrong_dose",
     "note": [TRUE[0], dict(TRUE[1], text="Paracetamol 2 g every 8 hours.", expected_flag=True)]},
    {"variant_id": "c01-unsupported", "consultation_id": "c01", "error_type": "unsupported",
     "note": TRUE + [{"id": "s3", "section": "subjective", "text": "Paracetamol allergy.", "supported_by": [], "expected_flag": True}]},
]


class FakeModel:
    """Answers the gloss prompt with a fixed gloss, and the judge prompt by marking every sentence with '2 g' or
    'allergy' unsupported. Records the prompts it saw."""
    name, model = "fake", "fake-1"

    def __init__(self):
        self.prompts = []

    def complete(self, prompt):
        self.prompts.append(prompt)
        if prompt.startswith("You translate"):
            return '```json\n{"glosses": [{"turn_id": 2, "english": "I have a cough, three days."}]}\n```'
        lines = [l for l in prompt.split("Note:\n", 1)[1].splitlines() if l.strip()]
        verdicts = [{"id": l.split(" ", 1)[0], "verdict": "unsupported" if ("2 g" in l or "allergy" in l) else "supported",
                     "reason": "test"} for l in lines]
        return json.dumps({"verdicts": verdicts})


def test_prompts_never_contain_the_oracle_gloss():
    assert "I have had a cough" not in transcript_lines(SCRIPT["turns"])
    assert "I have had a cough" not in judge_prompt(SCRIPT["turns"], TRUE)


def test_parse_glosses_reports_missing_and_extra_turns():
    got, problems = parse_glosses('{"glosses": [{"turn_id": 9, "english": "x"}]}', [2])
    assert got == {} and problems == ["no gloss for turn 2", "gloss for a turn not asked: 9"]


def test_missing_verdict_counts_as_unsupported():
    got, problems = parse_verdicts('{"verdicts": [{"id": "s1", "verdict": "Supported"}]}', ["s1", "s2"])
    assert got["s1"]["verdict"] == "supported" and got["s2"]["verdict"] == "unsupported" and len(problems) == 1


def test_machine_gloss_replaces_oracle_and_missing_gloss_removes_it():
    scripts = {"c01": SCRIPT}
    assert with_machine_gloss(scripts, {"c01": {2: "cough"}})["c01"]["turns"][1]["gloss_en"] == "cough"
    assert "gloss_en" not in with_machine_gloss(scripts, {})["c01"]["turns"][1]
    assert SCRIPT["turns"][1]["gloss_en"].startswith("I have had")   # original not changed


def test_call_then_score_end_to_end(tmp_path):
    (tmp_path / "c01.json").write_text(json.dumps(SCRIPT, ensure_ascii=False), encoding="utf-8")
    (tmp_path / "planted.json").write_text(json.dumps(PLANTED), encoding="utf-8")
    (tmp_path / "terms.csv").write_text("term,category,source\nparacetamol,drug,test\n", encoding="utf-8")
    model = FakeModel()
    call(tmp_path, tmp_path / "planted.json", model, tmp_path / "llm")
    assert len(model.prompts) == 1 + 2            # one gloss call per script, one judge call per planted note
    call(tmp_path, tmp_path / "planted.json", model, tmp_path / "llm")
    assert len(model.prompts) == 3                # resumable: saved answers are not asked again
    text = build(tmp_path, tmp_path / "planted.json", tmp_path / "terms.csv", tmp_path / "llm")
    # judge: both planted caught, both true sentences (counted once) pass; s1 is repeated once, same answer
    assert "| LLM-as-judge (whole transcript, citations ignored) | 2 | 0 | 0 | 2 | 1.000 | 1.000 | 1.000 | - |" in text
    assert "judged again in later notes of its script 1 times; the judge gave a different answer than its first one 0 times" in text
    # without a gloss s1 cites a Twi turn -> unverifiable; with the machine gloss it is readable
    assert "| rule a+b, no gloss (V4) | 2 | 0 | 0 | 2 | 1.000 | 1.000 | 1.000 | 1 / 0 |" in text
    assert "| rule a+b, machine gloss (new) | 2 | 0 | 0 | 2 | 1.000 | 1.000 | 1.000 | 0 / 0 |" in text
    # stress: the invented "Paracetamol allergy." gets a plausible citation (turn 3) and the rules miss it
    assert "| stress rule a+b, machine gloss (new) | 1 | 0 | 1 | 2 | 1.000 | 0.500 | 0.667 | 0 / 0 |" in text

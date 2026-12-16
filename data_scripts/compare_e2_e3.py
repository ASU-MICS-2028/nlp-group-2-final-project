"""Before/after table for E3: same 205 clips, zero-shot (E2) vs LoRA (E3), scored with our WER code (ADR-6).

Also groups seen vs held-out accents, and shows a sensitivity line without repetition-loop clips
(hypothesis more than twice as long as the reference). The headline numbers KEEP every clip.
Run: PYTHONPATH=src .venv/bin/python data_scripts/compare_e2_e3.py > evidence/e3-compare.txt
"""
import csv

from evaluation.wer import corpus_wer, words
from manifest.make_manifest import E1_HELD_OUT_ACCENTS, E1_SEEN_ACCENTS


def load(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return {r["id"]: r for r in csv.DictReader(handle)}


before = load("evidence/e2-whisper-small-zeroshot.csv")
after = load("evidence/e3-whisper-small-lora.csv")
assert before.keys() == after.keys(), "the two runs must cover the same clips"
assert all(before[i]["reference"] == after[i]["reference"] for i in before)


def line(name, ids):
    a = corpus_wer([(before[i]["reference"], before[i]["hypothesis"]) for i in ids])
    b = corpus_wer([(after[i]["reference"], after[i]["hypothesis"]) for i in ids])
    print(f"{name} | {len(ids)} | {a.ref_words} | {a.wer:.4f} | {b.wer:.4f} | {b.wer - a.wer:+.4f}")


def pick(test):
    return [i for i in before if test(before[i])]


loops = [i for i in after if len(words(after[i]["hypothesis"])) > 2 * len(words(after[i]["reference"]))]
loops_before = [i for i in before if len(words(before[i]["hypothesis"])) > 2 * len(words(before[i]["reference"]))]

print("group | clips | N | WER zero-shot | WER LoRA | change")
print("---|---|---|---|---|---")
line("ALL", list(before))
line("seen accents", pick(lambda r: r["accent"] in E1_SEEN_ACCENTS))
line("held-out accents", pick(lambda r: r["accent"] in E1_HELD_OUT_ACCENTS))
line("clinical", pick(lambda r: r["domain"] == "clinical"))
line("general", pick(lambda r: r["domain"] == "general"))
for accent in E1_SEEN_ACCENTS:
    line(f"{accent} (seen)", pick(lambda r, x=accent: r["accent"] == x))
for accent in E1_HELD_OUT_ACCENTS:
    line(f"{accent} (held out)", pick(lambda r, x=accent: r["accent"] == x))

for name, found in (("zero-shot", loops_before), ("LoRA", loops)):
    print(f"\nrepetition-loop clips, {name}: " + ", ".join(f"{i[-8:]} ({before[i]['accent']})" for i in found), end="")
print()
print("sensitivity only, loop clips (from either run) removed from BOTH runs:")
keep = [i for i in before if i not in loops and i not in loops_before]
line("ALL without loop clips", keep)
line("held-out without loop clips", [i for i in keep if before[i]["accent"] in E1_HELD_OUT_ACCENTS])
line("swahili without loop clips", [i for i in keep if before[i]["accent"] == "swahili"])

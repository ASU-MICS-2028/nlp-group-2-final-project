"""E2 vs E3 on the 640-clip E1 set: same clips, zero-shot vs LoRA, scored with our WER code (ADR-6).

The manifest's `group` says how E1 chose the clip. What matters for E3 is what OUR model trained on, so rows are
also grouped that way: swahili, idoma and ijaw are "seen" in AfriSpeech train but were not in our 360 clips.
Loop clips (hypothesis over twice the reference length, in either run) stay in the headline rows; the last rows
remove them from both runs as a sensitivity check.

Run: PYTHONPATH=src python data_scripts/compare_e2_e3_640.py data/e1-640/manifest.csv \
         evidence/e2-640-zeroshot.csv evidence/e3-640-lora.csv > evidence/e3-640-compare.txt
"""
import csv
import sys

from evaluation.wer import corpus_wer, words
from manifest.make_manifest import E1_SEEN_ACCENTS  # the accents E3 trained on


def load(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return {r["id"]: r for r in csv.DictReader(handle)}


meta, before, after = (load(p) for p in sys.argv[1:4])
assert meta.keys() == before.keys() == after.keys(), "the two runs must cover the same clips as the manifest"
assert all(before[i]["reference"] == after[i]["reference"] for i in meta)
failed = [i for i in meta if before[i]["status"] != "ok" or after[i]["status"] != "ok"]


def line(name, ids):
    a = corpus_wer([(before[i]["reference"], before[i]["hypothesis"]) for i in ids])
    b = corpus_wer([(after[i]["reference"], after[i]["hypothesis"]) for i in ids])
    print(f"{name} | {len(ids)} | {a.ref_words} | {a.wer:.4f} | {b.wer:.4f} | {b.wer - a.wer:+.4f}")


def pick(test, ids=None):
    return [i for i in (ids or meta) if test(meta[i])]


trained = lambda r: r["group"] == "ghana" or r["accent"] in E1_SEEN_ACCENTS  # noqa: E731
held = lambda r: r["group"] == "held-out"  # noqa: E731
not_in_subset = lambda r: not trained(r) and not held(r)  # noqa: E731
loops = {i for run in (before, after) for i in meta
         if len(words(run[i]["hypothesis"])) > 2 * len(words(run[i]["reference"]))}

print(f"clips {len(meta)}; failed input/model checks: {len(failed)}; loop clips: {len(loops)}\n")
print("group | clips | N | WER zero-shot | WER LoRA | change")
print("---|---|---|---|---|---")
line("ALL", list(meta))
line("accents E3 trained on", pick(trained))
line("in AfriSpeech train, not in our 360", pick(not_in_subset))
line("held out (no train clips at all)", pick(held))
for domain in ("clinical", "general"):
    line(domain, pick(lambda r, d=domain: r["domain"] == d))
for group in sorted({r["group"] for r in meta.values()}):
    line(f"E1 group {group}", pick(lambda r, g=group: r["group"] == g))
keep = [i for i in meta if i not in loops]
print("\nsensitivity only, loop clips removed from BOTH runs:")
line("ALL without loop clips", keep)
line("trained-on without loop clips", pick(trained, keep))
line("held out without loop clips", pick(held, keep))

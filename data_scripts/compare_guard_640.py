"""Loop guard on the 640 clips: WER with and without the token cap, for zero-shot and LoRA, on the same clips.
Run: PYTHONPATH=src python data_scripts/compare_guard_640.py > evidence/e3-640-guard-compare.txt
Inputs: evidence/e2-640-zeroshot.csv, e3-640-lora.csv (no guard) and e2-640-zeroshot-guard.csv, e3-640-lora-guard.csv.
"""
import csv

from evaluation.wer import corpus_wer, count_errors, words

L = lambda p: {r["id"]: r for r in csv.DictReader(open(p, encoding="utf-8"))}  # noqa: E731
m = L("data/e1-640/manifest.csv")
runs = {
    "zero-shot": L("evidence/e2-640-zeroshot.csv"), "zero-shot + guard": L("evidence/e2-640-zeroshot-guard.csv"),
    "LoRA": L("evidence/e3-640-lora.csv"), "LoRA + guard": L("evidence/e3-640-lora-guard.csv"),
}
assert all(set(r) == set(m) for r in runs.values()), "runs must cover the same 640 clips"
loop = lambda r: len(words(r["hypothesis"])) > 2 * len(words(r["reference"]))  # noqa: E731
groups = {
    "ALL": list(m),
    "accents E3 trained on": [i for i in m if m[i]["group"] in ("ghana", "seen:hausa", "seen:igbo", "seen:yoruba")],
    "in train, not in our 360": [i for i in m if m[i]["group"] in ("seen:swahili", "seen:idoma", "seen:ijaw")],
    "held out": [i for i in m if m[i]["group"] == "held-out"],
}
print("WER on the same 640 clips (lower is better)")
print("group | clips | " + " | ".join(runs))
for g, ids in groups.items():
    print(f"{g} | {len(ids)} | " + " | ".join(f"{corpus_wer([(r[i]['reference'], r[i]['hypothesis']) for i in ids]).wer:.4f}" for r in runs.values()))
print("\nclips whose transcript changed because of the guard (zero-shot, LoRA):",
      sum(runs["zero-shot"][i]["hypothesis"] != runs["zero-shot + guard"][i]["hypothesis"] for i in m),
      sum(runs["LoRA"][i]["hypothesis"] != runs["LoRA + guard"][i]["hypothesis"] for i in m))
print("flagged (hyp > 2x ref words):", {k: sum(loop(r[i]) for i in m) for k, r in runs.items()})
print("inserted words, all clips:", {k: sum(count_errors(r[i]['reference'], r[i]['hypothesis']).insertions for i in m) for k, r in runs.items()})

"""E2 vs E3 on the 640 clips: repetition loops and the held-out accents one by one.
A loop clip = hypothesis more than twice as long as the reference. Counts only; no clip is removed from any headline.
Run: PYTHONPATH=src python data_scripts/loops_640.py > evidence/e3-640-loops.txt
"""
import collections
import csv

from evaluation.wer import corpus_wer, count_errors, words

L = lambda p: {r["id"]: r for r in csv.DictReader(open(p, encoding="utf-8"))}  # noqa: E731
m, a, b = L("data/e1-640/manifest.csv"), L("evidence/e2-640-zeroshot.csv"), L("evidence/e3-640-lora.csv")
loop = lambda r: len(words(r["hypothesis"])) > 2 * len(words(r["reference"]))  # noqa: E731
la, lb = [i for i in m if loop(a[i])], [i for i in m if loop(b[i])]
ins = lambda run, ids: sum(count_errors(run[i]["reference"], run[i]["hypothesis"]).insertions for i in ids)  # noqa: E731
print(f"loop clips: zero-shot {len(la)}, LoRA {len(lb)}, in both {len(set(la) & set(lb))}")
print(f"inserted words inside loop clips: zero-shot {ins(a, la)}, LoRA {ins(b, lb)}")
print("LoRA-only loops by E1 group:", dict(collections.Counter(m[i]["group"] for i in lb if i not in la)))
print("zero-shot-only loops by E1 group:", dict(collections.Counter(m[i]["group"] for i in la if i not in lb)))
print("\nheld-out accents (no train clips at all): accent | clips | WER zero-shot | WER LoRA | change")
by = collections.defaultdict(list)
for i in m:
    if m[i]["group"] == "held-out":
        by[m[i]["accent"]].append(i)
rows = []
for accent, ids in by.items():
    wa = corpus_wer([(a[i]["reference"], a[i]["hypothesis"]) for i in ids]).wer
    wb = corpus_wer([(b[i]["reference"], b[i]["hypothesis"]) for i in ids]).wer
    rows.append((wb - wa, accent, len(ids), wa, wb))
for d, accent, n, wa, wb in sorted(rows):
    print(f"{accent} | {n} | {wa:.4f} | {wb:.4f} | {d:+.4f}")
print(f"\nheld-out accents better with LoRA: {sum(r[0] < 0 for r in rows)}, worse: {sum(r[0] > 0 for r in rows)}, same: {sum(r[0] == 0 for r in rows)}")

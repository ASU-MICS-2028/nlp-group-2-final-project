"""Which of the 17 'loop' clips are runaway text, and which only look long because the REFERENCE has words run together?
A flagged clip = hypothesis more than twice as many words as the reference (as in loops_640.py). Rough rule, ours:
if the hypothesis has at most 1.6x the reference's LETTERS, the text is not much longer (the reference just has fewer
'words' because they are glued together), so we call it a reference-formatting artifact; otherwise runaway text.
Run: PYTHONPATH=src python data_scripts/loops_classify_640.py [e2.csv e3.csv] > evidence/e3-640-loops-classified.txt
"""
import csv
import re
import sys

from evaluation.wer import count_errors, words

L = lambda p: {r["id"]: r for r in csv.DictReader(open(p, encoding="utf-8"))}  # noqa: E731
e2, e3 = (sys.argv[1], sys.argv[2]) if len(sys.argv) == 3 else ("evidence/e2-640-zeroshot.csv", "evidence/e3-640-lora.csv")
m, a, b = L("data/e1-640/manifest.csv"), L(e2), L(e3)
loop = lambda r: len(words(r["hypothesis"])) > 2 * len(words(r["reference"]))  # noqa: E731
letters = lambda t: len(re.sub(r"\W", "", t))  # noqa: E731
ratio = lambda r: letters(r["hypothesis"]) / max(1, letters(r["reference"]))  # noqa: E731
ids = [i for i in m if loop(a[i]) or loop(b[i])]
print("clip (last 6 of id) | flagged in zero-shot / LoRA | letters hyp/ref zero-shot, LoRA | ref words | verdict (rough rule, 1.6x letters)")
tot = {"zero-shot": [0, 0], "LoRA": [0, 0]}  # [runaway, artifact]
for i in ids:
    kinds = []
    for name, run in (("zero-shot", a), ("LoRA", b)):
        if loop(run[i]):
            k = 0 if ratio(run[i]) > 1.6 else 1
            tot[name][k] += 1
            kinds.append(f"{name}:{'runaway' if k == 0 else 'artifact'}")
    print(f"{i[-6:]} | {int(loop(a[i]))}/{int(loop(b[i]))} | {ratio(a[i]):.2f}, {ratio(b[i]):.2f} | {len(words(m[i]['reference']))} | {' '.join(kinds)}")
ins = lambda run, sel: sum(count_errors(run[i]["reference"], run[i]["hypothesis"]).insertions for i in sel)  # noqa: E731
print(f"\nflagged clips: zero-shot {sum(tot['zero-shot'])} (runaway {tot['zero-shot'][0]}, artifact {tot['zero-shot'][1]}); "
      f"LoRA {sum(tot['LoRA'])} (runaway {tot['LoRA'][0]}, artifact {tot['LoRA'][1]})")
big = [i for i in ids if loop(b[i]) and ratio(b[i]) > 5]
print(f"LoRA clips with more than 5x the reference's letters: {len(big)}; their inserted words: {ins(b, big)} of LoRA's {ins(b, [i for i in ids if loop(b[i])])} in flagged clips")

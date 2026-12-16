"""Pick 3 row groups per SEEN accent (clinical, at least 50 clips of that accent) spread across the train split.
Reads data/train-rowgroup-map.json (made by map_train_rowgroups.py), writes evidence/e3-train-rowgroups.json.
Deterministic: eligible groups sorted, then first / middle / last. Held-out accents are never listed."""
import json
import sys

sys.path.insert(0, "src")
from manifest.make_manifest import E1_HELD_OUT_ACCENTS, E1_SEEN_ACCENTS  # noqa: E402

rg_map = json.load(open("data/train-rowgroup-map.json"))
chosen: dict[str, list[int]] = {}
for accent in E1_SEEN_ACCENTS:
    eligible = sorted((f, int(g)) for f, groups in rg_map.items() for g, c in groups.items()
                      if c.get(f"{accent}|clinical", 0) >= 50)
    picks = [eligible[0], eligible[len(eligible) // 2], eligible[-1]]
    print(accent, len(eligible), "eligible row groups; picked", picks)
    for f, g in picks:
        chosen.setdefault(f, []).append(g)
assert not any(a in E1_HELD_OUT_ACCENTS for a in E1_SEEN_ACCENTS)
json.dump({f: sorted(set(g)) for f, g in chosen.items()}, open("evidence/e3-train-rowgroups.json", "w"), indent=1)

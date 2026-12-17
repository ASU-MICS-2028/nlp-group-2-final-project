"""Build the 640-clip E1 set (manifest.make_test_set, seed 42) and save its audio, reading parquet files instead of the
dataset viewer API, which rate-limits (HTTP 429). Same selection code, so the clip-id fingerprint must match
evidence/e1-test-set-counts.md. Train accent counts come from data/train-rowgroup-map.json (map_train_rowgroups.py).
Audio goes under data/ (git-ignored).

Run:  PYTHONPATH=src python data_scripts/prep_e1_from_parquet.py data/e1-640
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pyarrow.parquet as pq
import soundfile as sf
from huggingface_hub import HfFileSystem

from manifest.make_manifest import DATASET, safe_filename
from manifest.make_test_set import (MANIFEST_COLUMNS, id_fingerprint, manifest_rows, norm_accent, plan_groups, select,
                                    write_csv)
from models.transcribe import decode_audio

EXPECTED = "736a43bc49a91110"
COLUMNS = ["audio_id", "transcript", "accent", "domain", "duration", "speaker_id", "gender"]

out = Path(sys.argv[1])
(out / "clips").mkdir(parents=True, exist_ok=True)
fs = HfFileSystem()
rows, where = [], {}
for path in sorted(fs.glob(f"datasets/{DATASET}/data/test-*.parquet")):
    pf = pq.ParquetFile(fs.open(path))
    for group in range(pf.num_row_groups):
        for position, r in enumerate(pf.read_row_group(group, columns=COLUMNS).to_pylist()):
            r = {k: (v.strip() if isinstance(v, str) else v) for k, v in r.items()}
            r["row_idx"] = len(rows)
            where[r["audio_id"]] = (path, group, position)
            rows.append(r)
    print("indexed", path.split("/")[-1], len(rows), flush=True)

train_counts: Counter = Counter()
for groups in json.load(open("data/train-rowgroup-map.json")).values():
    for counts in groups.values():
        for key, n in counts.items():
            accent, domain = key.split("|")
            train_counts[(norm_accent(accent), domain)] += n

chosen = manifest_rows(select(rows, plan_groups(rows, train_counts)))
fingerprint = id_fingerprint(chosen)
print("clips", len(chosen), "fingerprint", fingerprint, flush=True)
if fingerprint != EXPECTED:
    sys.exit("FINGERPRINT MISMATCH: not the same test set as evidence/e1-test-set-counts.md")

needed = defaultdict(list)
for row in chosen:
    row["audio_path"] = str(Path("clips") / safe_filename(row["id"]))
    path, group, position = where[row["id"]]
    needed[(path, group)].append((position, row))
done = 0
for (path, group), items in sorted(needed.items()):
    if not all((out / row["audio_path"]).exists() for _, row in items):
        table = pq.ParquetFile(fs.open(path)).read_row_group(group, columns=["audio_id", "audio"])
        for position, row in items:
            clip = table.slice(position, 1).to_pylist()[0]
            assert clip["audio_id"] == row["id"], "position mismatch"
            samples, rate = decode_audio(clip["audio"]["bytes"])
            sf.write(out / row["audio_path"], samples, rate)
    done += len(items)
    print(f"audio {done}/{len(chosen)}", flush=True)
write_csv(chosen, out / "manifest.csv", MANIFEST_COLUMNS + ["audio_path"])
print("wrote", out / "manifest.csv")

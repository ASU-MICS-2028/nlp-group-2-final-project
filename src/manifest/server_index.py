"""Index an AfriSpeech-200 split through the Hugging Face dataset viewer API (text columns only, no audio).

Why: the parquet files are served from a CDN some networks block (our cloud sandbox does); the dataset viewer API
(datasets-server.huggingface.co) returns the same rows as JSON, 100 per request. Used by E1 (manifest.make_test_set).
Docs: https://huggingface.co/docs/dataset-viewer/rows  (rows endpoint: offset + length <= 100)

Run:  python -m manifest.server_index dev data/index/dev.csv
"""

from __future__ import annotations

import argparse
import csv
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://datasets-server.huggingface.co"
DATASET = "evie-8/afrispeech-200"   # same mirror as Prosit 3 (ADR-2 there)
COLUMNS = ["row_idx", "audio_id", "transcript", "accent", "domain", "duration", "speaker_id", "gender", "age_group", "country"]
PAGE = 100


def get_json(endpoint: str, retries: int = 4, **params) -> dict:
    url = f"{API}/{endpoint}?" + urllib.parse.urlencode(params)
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(url, timeout=60) as response:
                return json.load(response)
        except Exception:  # network hiccup or rate limit: wait 2, 4, 8 s and retry
            if attempt == retries - 1:
                raise
            time.sleep(2 ** (attempt + 1))
    raise RuntimeError("unreachable")


def fetch_split(split: str, dataset: str = DATASET) -> list[dict]:
    first = get_json("rows", dataset=dataset, config="default", split=split, offset=0, length=PAGE)
    total = first["num_rows_total"]
    rows = [dict(r["row"], row_idx=r["row_idx"]) for r in first["rows"]]
    for offset in range(PAGE, total, PAGE):
        rows += [dict(r["row"], row_idx=r["row_idx"]) for r in get_json(
            "rows", dataset=dataset, config="default", split=split, offset=offset, length=PAGE)["rows"]]
    if len(rows) != total:
        raise ValueError(f"{split}: got {len(rows)} rows, API says {total}")
    return [{c: (r[c].strip() if isinstance(r[c], str) else r[c]) for c in COLUMNS} for r in rows]


def count_rows(split: str, where: str, dataset: str = DATASET) -> int:
    """Rows matching a SQL-like filter, e.g. "accent"='twi' (dataset viewer /filter endpoint)."""
    return get_json("filter", dataset=dataset, config="default", split=split, where=where,
                    offset=0, length=1)["num_rows_total"]


def download_audio(split: str, row_idx: int, audio_id: str, out_path: str | Path, dataset: str = DATASET) -> Path:
    """Save one clip's audio (as the viewer serves it, WAV) to out_path. Checks the row really is audio_id.
    Audio goes under data/ (git-ignored): never commit it (AfriSpeech licence, AGENTS.md)."""
    data = get_json("rows", dataset=dataset, config="default", split=split, offset=int(row_idx), length=1)
    row = data["rows"][0]["row"]
    if row["audio_id"] != audio_id:
        raise ValueError(f"row {row_idx} of {split} is {row['audio_id']}, expected {audio_id}")
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(row["audio"][0]["src"], timeout=120) as response:
        out_path.write_bytes(response.read())
    return out_path


def write_index(rows: list[dict], path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("split", choices=["dev", "test", "train"])
    ap.add_argument("out", type=Path)
    args = ap.parse_args(argv)
    rows = fetch_split(args.split)
    write_index(rows, args.out)
    print(f"{args.split}: {len(rows)} rows -> {args.out}")


if __name__ == "__main__":
    main()

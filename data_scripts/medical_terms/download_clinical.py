"""Download the TEXT of every clinical AfriSpeech-200 clip in the dev and test splits (no audio).

Uses the Hugging Face datasets-server /filter API, 100 rows per call (about 15 minutes in total).
Resumable: if the output file already has rows for a split, it continues after them.
The output is data, so keep it under data/ (git-ignored); never commit it.

Run:  python data_scripts/medical_terms/download_clinical.py data/afrispeech_clinical.csv
"""
import csv
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://datasets-server.huggingface.co/filter?"
DATASET = "evie-8/afrispeech-200"


def fetch(split: str, offset: int) -> dict:
    query = urllib.parse.urlencode({"dataset": DATASET, "config": "default", "split": split,
                                    "where": "\"domain\"='clinical'", "offset": offset, "length": 100})
    for attempt in range(3):
        try:
            return json.load(urllib.request.urlopen(API + query, timeout=60))
        except Exception as err:  # network hiccup or rate limit: wait and retry
            print("retry", attempt + 1, err, flush=True)
            time.sleep(5)
    raise RuntimeError(f"datasets-server failed 3 times at {split} offset {offset}")


def main(out_path: str) -> None:
    out = Path(out_path)
    done = {"dev": 0, "test": 0}
    if out.exists():
        for row in csv.DictReader(out.open(encoding="utf-8")):
            done[row["split"]] += 1
    new_file = not out.exists()
    with out.open("a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if new_file:
            writer.writerow(["split", "audio_id", "accent", "transcript"])
        for split in ("dev", "test"):
            offset = done[split]
            while True:
                page = fetch(split, offset)
                for item in page["rows"]:
                    row = item["row"]
                    writer.writerow([split, row["audio_id"], row["accent"], row["transcript"]])
                f.flush()
                offset += len(page["rows"])
                print(split, offset, "/", page["num_rows_total"], flush=True)
                if offset >= page["num_rows_total"] or not page["rows"]:
                    break


if __name__ == "__main__":
    main(sys.argv[1])

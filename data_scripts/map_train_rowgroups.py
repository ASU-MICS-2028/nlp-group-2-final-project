"""Writes a map {file: {row group: {accent|domain: count}}} for the train split (text columns only, no audio).
E3 uses it to find the row groups that hold our seen accents. Slow (about 40 min): one request per row group."""
import json, collections, sys
import pyarrow.parquet as pq
from huggingface_hub import HfFileSystem
fs=HfFileSystem(); out={}
for path in sorted(fs.glob("datasets/evie-8/afrispeech-200/data/train-*.parquet")):
    pf=pq.ParquetFile(fs.open(path)); name=path.split("datasets/evie-8/afrispeech-200/")[1]; out[name]={}
    for g in range(pf.num_row_groups):
        t=pf.read_row_group(g,columns=["accent","domain"]).to_pylist()
        c=collections.Counter(f"{r['accent']}|{r['domain']}" for r in t); out[name][g]=dict(c)
    print(name, flush=True)
    json.dump(out, open("data/train-rowgroup-map.json","w"))

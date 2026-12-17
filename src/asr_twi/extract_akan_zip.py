"""T1: extract UGSpeechData's Akan.zip, which normal tools cannot fully open.

Why this exists (evidence/t1-akan-data-card.md): Akan.zip holds about 1.96 GB more bytes than its table of contents
accounts for, so the table's positions are wrong. `unzip` skipped 2,731 of 18,787 clips, macOS `ditto` and `tar`
stopped early, and Python's zipfile refuses to open entries.

How it works, in plain words: the table of contents still has the right NAME, SIZE and CHECKSUM (CRC) of every file;
only the positions are wrong. So we walk through the zip from the start, find each file's own small header
("PK\\x03\\x04" + its name), look up its size and CRC by name, unpack it, and keep it ONLY if the CRC matches.
Bytes that are not a known file are skipped. At the end we report anything that was not found.

Run:
  python -m asr_twi.extract_akan_zip --zip ~/Downloads/Akan.zip --out <folder outside the repo>
"""

from __future__ import annotations

import argparse
import struct
import zipfile
import zlib
from pathlib import Path

LOCAL_SIG = b"PK\x03\x04"
LOCAL_HEADER = struct.Struct("<IHHHHHIIIHH")  # 30 bytes
CHUNK = 1 << 20


def read_table(zip_path: Path) -> dict[str, zipfile.ZipInfo]:
    """Name -> size/CRC/method from the zip's table of contents (that part of it is still correct)."""
    with zipfile.ZipFile(zip_path) as z:
        return {i.filename: i for i in z.infolist()}


def unpack(data: bytes, method: int) -> bytes:
    if method == zipfile.ZIP_STORED:
        return data
    if method == zipfile.ZIP_DEFLATED:
        return zlib.decompressobj(-15).decompress(data)
    raise ValueError(f"unsupported compression method {method}")


def safe_target(out_dir: Path, name: str) -> Path:
    """Refuse names that would write outside out_dir (e.g. '../x')."""
    target = (out_dir / name).resolve()
    if not target.is_relative_to(out_dir.resolve()):
        raise ValueError(f"unsafe path in zip: {name!r}")
    return target


def extract(zip_path: Path, out_dir: Path) -> dict[str, int]:
    """Walk the zip, write every file whose CRC matches. Returns counts."""
    table = read_table(zip_path)
    done: set[str] = set()
    counts = {"written": 0, "crc_mismatch": 0, "skipped_bytes": 0}
    size = zip_path.stat().st_size
    with open(zip_path, "rb") as f:
        pos = 0
        while pos < size:
            f.seek(pos)
            header = f.read(LOCAL_HEADER.size)
            if len(header) < LOCAL_HEADER.size or header[:4] != LOCAL_SIG:
                nxt = find_next_header(f, pos + 1, size)
                counts["skipped_bytes"] += nxt - pos
                pos = nxt
                continue
            *_, name_len, extra_len = LOCAL_HEADER.unpack(header)
            name = f.read(name_len).decode("utf-8", errors="replace")
            info = table.get(name)
            data_start = pos + LOCAL_HEADER.size + name_len + extra_len
            if info is None or name in done:
                pos += 4  # not a file we know (or already have): look for the next header
                continue
            if info.is_dir():
                safe_target(out_dir, name).mkdir(parents=True, exist_ok=True)
                done.add(name)
                pos = data_start
                continue
            f.seek(data_start)
            raw = f.read(info.compress_size)
            try:
                content = unpack(raw, info.compress_type) if len(raw) == info.compress_size else b""
            except zlib.error:
                content = b""  # corrupt bytes at this spot: treated like a CRC mismatch below
            if len(content) == info.file_size and zlib.crc32(content) == info.CRC:
                target = safe_target(out_dir, name)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(content)
                done.add(name)
                counts["written"] += 1
                pos = data_start + info.compress_size
            else:
                counts["crc_mismatch"] += 1
                pos += 4
    missing = sorted(n for n, i in table.items() if n not in done and not i.is_dir())
    counts["missing"] = len(missing)
    for n in missing[:10]:
        print("missing:", n)
    return counts


def find_next_header(f, start: int, size: int) -> int:
    """Position of the next 'PK\\x03\\x04' at or after start, or size if none."""
    pos = start
    while pos < size:
        f.seek(pos)
        block = f.read(CHUNK + 3)
        i = block.find(LOCAL_SIG)
        if i >= 0:
            return pos + i
        pos += CHUNK
    return size


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--zip", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    a = p.parse_args(argv)
    counts = extract(a.zip.expanduser(), a.out.expanduser())
    print(", ".join(f"{k}: {v}" for k, v in counts.items()))


if __name__ == "__main__":
    main()

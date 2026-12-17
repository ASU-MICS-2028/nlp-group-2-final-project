"""T1: turn the unzipped UGSpeechData Akan folder into train/test lists of clips (manifests).

Input: the folder you get from `python -m asr_twi.extract_akan_zip` (not `unzip`: on the full file `unzip` skipped
2,731 clips, see evidence/t1-akan-extract-and-manifest.txt). It holds `audios/*.mp3` and one spreadsheet with the transcripts.

What it does, in order:
1. Read the spreadsheet: audio file name, transcript, speaker, gender.
2. Drop rows we cannot use (no transcript, or the mp3 is missing) and count them.
3. Clean the transcript: swap lookalike symbols for the real Twi letters (Ↄ -> ɔ, ℇ -> ɛ, curly quotes -> ').
4. Split BY SPEAKER with a fixed seed: test speakers never appear in train, so the test score is fair.
   Test takes at most `--per-speaker` clips from each test speaker, so one talkative speaker can't fill the test set.
5. Write train.csv and test.csv (id, audio_path, reference, speaker, gender) and print the counts.

Audio is NOT copied or converted here: the models load each mp3 as 16 kHz mono when they read it.
The CSVs point at audio on your own disk or Google Drive, so they stay out of git (data/ is git-ignored).

Run (laptop or Colab):
  PYTHONPATH=src python -m asr_twi.make_akan_manifest --akan-dir "<path>/Akan/selected transcribed audios" --out data/akan
"""

from __future__ import annotations

import argparse
import csv
import random
from dataclasses import dataclass
from pathlib import Path

# Lookalike symbols found in the transcripts (counts in evidence/t1-akan-data-card.md) -> the real Twi letters.
TWI_FIXES = {
    "Ↄ": "Ɔ",  # Ↄ (reversed Roman numeral) -> Ɔ
    "ↄ": "ɔ",  # ↄ -> ɔ
    "ℇ": "Ɛ",  # ℇ (Euler constant sign) -> Ɛ
    "’": "'",  # ’ curly apostrophe
    "‘": "'",  # ‘
}

MANIFEST_COLUMNS = ["id", "audio_path", "reference", "speaker", "gender"]


@dataclass(frozen=True)
class Clip:
    id: str
    audio_path: str
    reference: str
    speaker: str
    gender: str


def clean_twi_text(text: str) -> str:
    """Swap lookalike symbols for real Twi letters and collapse spaces. Keeps case and punctuation (WER code
    lower-cases and strips punctuation later, ADR-6)."""
    for wrong, right in TWI_FIXES.items():
        text = text.replace(wrong, right)
    return " ".join(text.split())


def find_spreadsheet(akan_dir: Path) -> Path:
    sheets = sorted(akan_dir.glob("*.xlsx"))
    if len(sheets) != 1:
        raise FileNotFoundError(f"expected exactly one .xlsx in {akan_dir}, found {len(sheets)}")
    return sheets[0]


def read_rows(xlsx: Path) -> list[dict[str, str]]:
    """Read the first sheet as a list of {column: text}. Needs openpyxl."""
    from openpyxl import load_workbook

    sheet = load_workbook(xlsx, read_only=True).worksheets[0]
    rows = sheet.iter_rows(values_only=True)
    header = [str(h).strip() if h is not None else "" for h in next(rows)]
    return [{h: ("" if v is None else str(v)) for h, v in zip(header, row)} for row in rows]


def load_clips(akan_dir: Path) -> tuple[list[Clip], dict[str, int]]:
    """Turn spreadsheet rows into clips. Returns (usable clips, counts of dropped rows by reason)."""
    audio_dir = akan_dir / "audios"
    dropped = {"empty transcript": 0, "missing audio": 0, "duplicate file": 0}
    clips: list[Clip] = []
    seen: set[str] = set()
    for row in read_rows(find_spreadsheet(akan_dir)):
        name = row.get("Full Filename", "").strip()
        text = clean_twi_text(row.get("Transcriptions", ""))
        if not text:
            dropped["empty transcript"] += 1
            continue
        if name in seen:
            dropped["duplicate file"] += 1
            continue
        path = audio_dir / name
        if not name or not path.is_file():
            dropped["missing audio"] += 1
            continue
        seen.add(name)
        clips.append(Clip(Path(name).stem, str(path), text, row.get("SPEAKER_ID", "").strip(), row.get("GENDER", "")))
    return clips, dropped


def split_by_speaker(clips: list[Clip], test_clips: int, per_speaker: int, seed: int) -> tuple[list[Clip], list[Clip]]:
    """Pick test speakers at random (fixed seed) until the test set has `test_clips` clips, taking at most
    `per_speaker` clips from each. All clips of test speakers are kept out of train, even the ones not used."""
    by_speaker: dict[str, list[Clip]] = {}
    for c in clips:
        by_speaker.setdefault(c.speaker, []).append(c)
    speakers = sorted(by_speaker)  # sorted first, so the result never depends on spreadsheet order
    rng = random.Random(seed)
    rng.shuffle(speakers)

    test: list[Clip] = []
    test_speakers: set[str] = set()
    for s in speakers:
        if len(test) >= test_clips:
            break
        own = sorted(by_speaker[s], key=lambda c: c.id)
        test.extend(rng.sample(own, min(per_speaker, len(own), test_clips - len(test))))
        test_speakers.add(s)
    if len(test) < test_clips:
        raise ValueError(f"only {len(test)} test clips possible; asked for {test_clips}")
    train = sorted((c for c in clips if c.speaker not in test_speakers), key=lambda c: c.id)
    return train, sorted(test, key=lambda c: c.id)


def write_manifest(clips: list[Clip], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(MANIFEST_COLUMNS)
        for c in clips:
            w.writerow([c.id, c.audio_path, c.reference, c.speaker, c.gender])


def summary(train: list[Clip], test: list[Clip], dropped: dict[str, int], seed: int) -> str:
    def line(name: str, cs: list[Clip]) -> str:
        speakers = {c.speaker for c in cs}
        female = sum(c.gender.lower() == "female" for c in cs)
        return f"{name}: {len(cs)} clips, {len(speakers)} speakers, {female} female clips"

    overlap = {c.speaker for c in train} & {c.speaker for c in test}
    return "\n".join(
        [
            f"seed: {seed}",
            line("train", train),
            line("test", test),
            f"speakers in both train and test: {len(overlap)}",
            "dropped rows: " + ", ".join(f"{k} {v}" for k, v in dropped.items()),
        ]
    )


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--akan-dir", required=True, type=Path, help="folder with audios/ and the .xlsx")
    p.add_argument("--out", required=True, type=Path, help="where train.csv and test.csv go (keep under data/)")
    p.add_argument("--test-clips", type=int, default=500)
    p.add_argument("--per-speaker", type=int, default=10)
    p.add_argument("--seed", type=int, default=42)
    a = p.parse_args(argv)

    clips, dropped = load_clips(a.akan_dir)
    train, test = split_by_speaker(clips, a.test_clips, a.per_speaker, a.seed)
    write_manifest(train, a.out / "train.csv")
    write_manifest(test, a.out / "test.csv")
    print(summary(train, test, dropped, a.seed))


if __name__ == "__main__":
    main()

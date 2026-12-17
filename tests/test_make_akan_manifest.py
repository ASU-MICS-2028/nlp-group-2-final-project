"""Tests for asr_twi.make_akan_manifest (T1), on a tiny fake Akan folder: no real audio or data needed."""

import csv

import pytest

openpyxl = pytest.importorskip("openpyxl")

from asr_twi.make_akan_manifest import Clip, clean_twi_text, load_clips, main, split_by_speaker

HEADER = ["unamed", "Full Filename", "Transcriptions", "SPEAKER_ID", "GENDER"]


def make_akan_dir(tmp_path, rows, missing_audio=()):
    """Write a fake spreadsheet and empty mp3 files (except those listed in missing_audio)."""
    akan = tmp_path / "akan"
    (akan / "audios").mkdir(parents=True)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(HEADER)
    for i, (name, text, speaker, gender) in enumerate(rows):
        ws.append([i, name, text, speaker, gender])
        if name and name not in missing_audio:
            (akan / "audios" / name).write_bytes(b"")
    wb.save(akan / "transcripts.xlsx")
    return akan


def fake_clips(n_speakers, clips_each):
    return [
        Clip(f"s{s}_c{c}", f"/x/s{s}_c{c}.mp3", "text", f"s{s}", "Female" if s % 2 else "Male")
        for s in range(n_speakers)
        for c in range(clips_each)
    ]


def test_clean_twi_text_swaps_lookalike_letters():
    assert clean_twi_text("Ↄkↄℇ ne no’") == "ƆkɔƐ ne no'"


def test_clean_twi_text_collapses_spaces_and_keeps_real_letters():
    assert clean_twi_text("  Ɔkɔ   ɛdan  ") == "Ɔkɔ ɛdan"


def test_load_clips_drops_empty_missing_and_duplicate(tmp_path):
    rows = [
        ("a.mp3", "Ɔkɔ fie", "1", "Male"),
        ("b.mp3", "", "1", "Male"),  # empty transcript
        ("c.mp3", "ɛdan", "2", "Female"),  # mp3 missing on disk
        ("a.mp3", "Ɔkɔ fie", "1", "Male"),  # same file twice
    ]
    clips, dropped = load_clips(make_akan_dir(tmp_path, rows, missing_audio={"c.mp3"}))
    assert [c.id for c in clips] == ["a"]
    assert dropped == {"empty transcript": 1, "missing audio": 1, "duplicate file": 1}


def test_split_never_puts_a_speaker_in_both():
    train, test = split_by_speaker(fake_clips(20, 8), test_clips=30, per_speaker=10, seed=42)
    assert len(test) == 30
    assert not {c.speaker for c in train} & {c.speaker for c in test}


def test_split_caps_clips_per_test_speaker():
    clips = fake_clips(10, 5) + [Clip(f"big_{i}", "/x", "t", "big", "Male") for i in range(500)]
    _, test = split_by_speaker(clips, test_clips=20, per_speaker=3, seed=1)
    per = {}
    for c in test:
        per[c.speaker] = per.get(c.speaker, 0) + 1
    assert max(per.values()) <= 3


def test_split_is_the_same_for_the_same_seed_and_any_input_order():
    clips = fake_clips(30, 6)
    a = split_by_speaker(clips, 40, 5, seed=7)
    b = split_by_speaker(list(reversed(clips)), 40, 5, seed=7)
    assert a == b
    assert split_by_speaker(clips, 40, 5, seed=8) != a


def test_split_fails_loudly_if_test_set_too_big():
    with pytest.raises(ValueError):
        split_by_speaker(fake_clips(2, 3), test_clips=100, per_speaker=10, seed=0)


def test_main_writes_both_csvs(tmp_path, capsys):
    rows = [(f"s{s}_{c}.mp3", "Ɔkɔ fie", str(s), "Male") for s in range(6) for c in range(4)]
    akan = make_akan_dir(tmp_path, rows)
    main(["--akan-dir", str(akan), "--out", str(tmp_path / "out"), "--test-clips", "4", "--per-speaker", "2"])
    with open(tmp_path / "out" / "test.csv", encoding="utf-8") as f:
        test = list(csv.DictReader(f))
    with open(tmp_path / "out" / "train.csv", encoding="utf-8") as f:
        train = list(csv.DictReader(f))
    assert len(test) == 4 and len(train) == 16  # 2 test speakers x 2 clips; their other clips are left out
    assert "speakers in both train and test: 0" in capsys.readouterr().out

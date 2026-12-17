"""Tests for asr_twi.extract_akan_zip on small zips we break on purpose (like the real Akan.zip)."""

import zipfile

import pytest

from asr_twi.extract_akan_zip import extract, safe_target

FILES = {"Akan/a.mp3": b"aaaa" * 500, "Akan/b.mp3": b"bbbb" * 500, "Akan/c.xlsx": b"sheet"}


def make_zip(path):
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for name, data in FILES.items():
            z.writestr(name, data)
    return path.read_bytes()


def insert_junk_after_first_file(raw: bytes) -> bytes:
    """Put junk between the 1st and 2nd file, so the table of contents points to the wrong places."""
    second = raw.index(b"PK\x03\x04", 4)
    return raw[:second] + b"JUNK" * 250 + raw[second:]


def test_normal_zip_extracts_everything(tmp_path):
    make_zip(tmp_path / "ok.zip")
    counts = extract(tmp_path / "ok.zip", tmp_path / "out")
    assert counts["written"] == 3 and counts["missing"] == 0
    for name, data in FILES.items():
        assert (tmp_path / "out" / name).read_bytes() == data


def test_junk_inside_zip_is_skipped_and_all_files_recovered(tmp_path):
    raw = make_zip(tmp_path / "ok.zip")
    broken = tmp_path / "broken.zip"
    broken.write_bytes(insert_junk_after_first_file(raw))
    with zipfile.ZipFile(broken) as z:  # same failure as the real file: Python can't read every entry
        with pytest.raises(zipfile.BadZipFile):  # (zipfile shifts all positions by the junk size, so a.mp3 breaks)
            z.read("Akan/a.mp3")
    counts = extract(broken, tmp_path / "out")
    assert counts["written"] == 3 and counts["missing"] == 0
    assert counts["skipped_bytes"] >= 1000  # the junk, plus the table of contents at the end of the file
    assert (tmp_path / "out" / "Akan/b.mp3").read_bytes() == FILES["Akan/b.mp3"]


def test_damaged_file_is_not_written_and_is_reported_missing(tmp_path):
    raw = bytearray(make_zip(tmp_path / "ok.zip"))
    start = raw.index(b"Akan/a.mp3") + len("Akan/a.mp3") + 5  # inside a.mp3's compressed bytes
    raw[start : start + 4] = b"\x00\xff\x00\xff"
    damaged = tmp_path / "damaged.zip"
    damaged.write_bytes(bytes(raw))
    counts = extract(damaged, tmp_path / "out")
    assert counts["missing"] == 1 and counts["written"] == 2
    assert not (tmp_path / "out" / "Akan/a.mp3").exists()


def test_names_that_escape_the_output_folder_are_refused(tmp_path):
    with pytest.raises(ValueError):
        safe_target(tmp_path, "../evil.txt")

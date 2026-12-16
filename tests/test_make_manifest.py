# From nlp-group-2-prosit-3/tests/test_make_manifest.py, copied 2026-12-15 (PLAN P0.5).
"""Tests for manifest.make_manifest that need no downloads (PLAN D1)."""

import numpy as np
import pytest
import soundfile as sf

from evaluation.run_eval import load_manifest
from manifest.make_manifest import (
    E1_HELD_OUT_ACCENTS,
    E1_SEEN_ACCENTS,
    ClipRef,
    safe_filename,
    select_clips,
    select_e1,
    select_e3_train,
    write_manifest,
)


def _ref(audio_id: str, accent: str = "setswana", domain: str = "clinical") -> ClipRef:
    return ClipRef(audio_id, f"text {audio_id}", accent, domain, 3.0, "data/dev-0.parquet", 0, 0)


REFS = [_ref(f"id{i:02d}") for i in range(30)] + [_ref("other", accent="yoruba"), _ref("gen", domain="general")]


def test_same_seed_same_clips():
    a = select_clips(REFS, "setswana", "clinical", set(), 5, seed=42)
    b = select_clips(list(reversed(REFS)), "setswana", "clinical", set(), 5, seed=42)
    assert [r.audio_id for r in a] == [r.audio_id for r in b]  # input order must not matter


def test_different_seed_different_clips():
    a = select_clips(REFS, "setswana", "clinical", set(), 5, seed=42)
    b = select_clips(REFS, "setswana", "clinical", set(), 5, seed=7)
    assert [r.audio_id for r in a] != [r.audio_id for r in b]


def test_filters_accent_domain_and_excluded():
    chosen = select_clips(REFS, "setswana", "clinical", {"id00"}, 29, seed=42)
    ids = {r.audio_id for r in chosen}
    assert "id00" not in ids and "other" not in ids and "gen" not in ids
    assert len(ids) == 29


def test_too_few_eligible_fails_loudly():
    with pytest.raises(ValueError, match="only 30 eligible"):
        select_clips(REFS, "setswana", "clinical", set(), 31, seed=42)


def test_safe_filename_has_no_slash():
    assert safe_filename("abc/def") == "abc__def.wav"


def test_manifest_is_readable_by_run_eval(tmp_path):
    (tmp_path / "clips").mkdir()
    sf.write(tmp_path / "clips" / "a__b.wav", np.zeros(16_000, dtype=np.float32), 16_000)
    write_manifest([{"id": "a/b", "audio_path": "clips/a__b.wav", "reference": "rickets in children",
                     "accent": "setswana", "domain": "clinical", "duration": "1.00"}], tmp_path / "manifest.csv")
    rows = load_manifest(tmp_path / "manifest.csv")
    assert rows[0]["audio_path"] == str(tmp_path / "clips" / "a__b.wav")  # resolved next to the manifest


def _e1_refs():
    refs = []
    for accent in E1_SEEN_ACCENTS + E1_HELD_OUT_ACCENTS:
        refs += [_ref(f"{accent}-c{i}", accent, "clinical") for i in range(20)]
        # only some accents have enough general clips; "shona" has 3 (too few -> skipped, not an error)
        refs += [_ref(f"{accent}-g{i}", accent, "general") for i in range(3 if accent == "shona" else 12)]
    return refs


def test_e1_counts_and_no_overlap_between_seen_and_held_out():
    chosen = select_e1(_e1_refs(), seed=42, exclude=set())
    by = {}
    for r in chosen:
        by[(r.accent, r.domain)] = by.get((r.accent, r.domain), 0) + 1
    assert all(by[(a, "clinical")] == 15 for a in E1_SEEN_ACCENTS + E1_HELD_OUT_ACCENTS)
    assert ("shona", "general") not in by and by[("twi", "general")] == 10
    assert len(chosen) == 9 * 15 + 8 * 10
    assert not set(E1_SEEN_ACCENTS) & set(E1_HELD_OUT_ACCENTS)
    assert len({r.audio_id for r in chosen}) == len(chosen)  # no clip twice


def test_e1_is_reproducible_and_respects_exclusions():
    a = select_e1(_e1_refs(), 42, set())
    b = select_e1(list(reversed(_e1_refs())), 42, {"twi-c0"})
    assert [r.audio_id for r in a if r.audio_id != "twi-c0"] != [] and "twi-c0" not in {r.audio_id for r in b}
    assert [r.audio_id for r in a] == [r.audio_id for r in select_e1(list(reversed(_e1_refs())), 42, set())]


def _train_refs():
    return [_ref(f"{a}-{i}", a, "clinical") for a in E1_SEEN_ACCENTS + E1_HELD_OUT_ACCENTS for i in range(70)]


def test_e3_train_never_contains_held_out_accents():
    chosen = select_e3_train(_train_refs(), seed=42)
    assert {r.accent for r in chosen} == set(E1_SEEN_ACCENTS)
    assert all(r.domain == "clinical" for r in chosen)
    assert len(chosen) == 6 * 60


def test_e3_train_too_few_clips_fails_loudly():
    with pytest.raises(ValueError, match="eligible"):
        select_e3_train(_e1_refs(), seed=42)  # only 20 per accent, need 60

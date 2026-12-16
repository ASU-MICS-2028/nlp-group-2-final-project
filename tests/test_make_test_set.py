"""Tests for the E1 test-set builder (src/manifest/make_test_set.py) on a small made-up index (no real data)."""

from collections import Counter

import pytest

from manifest import make_test_set as m


def row(i, accent, domain="clinical", speaker=None, duration=5.0):
    return {"row_idx": str(i), "audio_id": f"id{i:04d}", "transcript": f"text {i}", "accent": accent,
            "domain": domain, "duration": str(duration), "speaker_id": speaker or f"{accent}-sp{i % 7}",
            "gender": "Female", "age_group": "26-40", "country": "NG"}


def make_index():
    rows, i = [], 0
    for accent, n in [("yoruba", 60), ("igbo", 50), ("Twi", 12), ("akan (fante)", 4), ("isizulu", 40),
                      ("ukwuani", 15), ("bette", 3)]:
        for domain in ("clinical", "general"):
            for _ in range(n):
                rows.append(row(i, accent, domain))
                i += 1
    return rows


TRAIN = Counter({("yoruba", "clinical"): 900, ("igbo", "clinical"): 500, ("zulu", "clinical"): 300,
                 ("yoruba", "general"): 10, ("twi", "clinical"): 40})


def test_aliases_and_case_are_merged():
    assert m.norm_accent(" IsiZulu ") == "zulu" and m.norm_accent("Akan  (Fante)") == "akan (fante)"


def test_mixed_and_variant_labels_are_never_held_out():
    assert not m.is_single_accent("igbo and yoruba") and not m.is_single_accent("ijaw(nembe)")
    assert not m.is_single_accent("english") and m.is_single_accent("ukwuani")


def test_groups_seen_heldout_ghana():
    groups = m.plan_groups(make_index(), TRAIN, seen_k=2)
    assert groups["seen:yoruba"] == {"yoruba"} and groups["seen:igbo"] == {"igbo"}
    assert "seen:zulu" not in groups                     # zulu is seen but only k=2 seen groups are kept
    assert groups["held-out"] == {"ukwuani"}             # bette has < 5 clips; zulu (isizulu) is not held out
    assert groups["ghana"] == m.GHANA


def test_same_seed_same_clips_and_other_seed_differs():
    idx = make_index()
    groups = m.plan_groups(idx, TRAIN, seen_k=2)
    a = [r["audio_id"] for r in m.select(idx, groups, seed=42)]
    b = [r["audio_id"] for r in m.select(list(reversed(idx)), groups, seed=42)]   # input order must not matter
    c = [r["audio_id"] for r in m.select(idx, groups, seed=7)]
    assert sorted(a) == sorted(b) and sorted(a) != sorted(c)


def test_counts_per_cell_and_speaker_cap():
    idx = make_index()
    rows = m.manifest_rows(m.select(idx, m.plan_groups(idx, TRAIN, seen_k=2)))
    cells = Counter((r["group"], r["domain"]) for r in rows)
    assert cells[("seen:yoruba", "clinical")] == 30 and cells[("seen:yoruba", "general")] == 15
    assert cells[("ghana", "clinical")] == 16                 # all Twi + Fante clips, no sampling
    assert cells[("held-out", "clinical")] == 10 and ("held-out", "general") not in cells
    per_speaker = Counter((r["group"], r["domain"], r["speaker_id"]) for r in rows if r["group"] != "ghana")
    assert max(per_speaker.values()) <= m.MAX_PER_SPEAKER


def test_changing_one_group_does_not_change_another():
    idx = make_index()
    g1 = m.plan_groups(idx, TRAIN, seen_k=2)
    g2 = dict(g1)
    del g2["seen:igbo"]
    pick = lambda g: sorted(r["audio_id"] for r in m.select(idx, g) if r["group"] == "seen:yoruba")
    assert pick(g1) == pick(g2)


def test_too_few_clips_takes_what_exists():
    rows = [row(i, "kanuri", speaker="one") for i in range(20)]
    assert len(m.capped_sample(rows, 10, m.rng_for(42, "x"), max_per_speaker=5)) == 5


def test_fingerprint_ignores_order():
    rows = [{"id": "b"}, {"id": "a"}]
    assert m.id_fingerprint(rows) == m.id_fingerprint(list(reversed(rows)))


def test_cli_writes_manifest_and_counts(tmp_path):
    idx = make_index()
    test_csv, train_csv = tmp_path / "test.csv", tmp_path / "train.csv"
    m.write_csv(idx, test_csv, list(idx[0]))
    train = [row(10000 + i, "yoruba") for i in range(5)] + [row(20000 + i, "igbo") for i in range(3)]
    m.write_csv(train, train_csv, list(train[0]))
    m.main([str(test_csv), str(train_csv), "--out", str(tmp_path / "e1.csv"), "--counts", str(tmp_path / "c.md")])
    text = (tmp_path / "c.md").read_text()
    assert "| ghana |" in text and "fingerprint" in text and (tmp_path / "e1.csv").exists()

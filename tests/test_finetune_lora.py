"""Tests for the E3 training script that need no model download."""

from asr_english.finetune_lora import make_batches

ROWS = [{"id": str(i)} for i in range(10)]


def _ids(batches):
    return [r["id"] for batch in batches for r in batch]


def test_batches_cover_every_clip_once():
    batches = make_batches(ROWS, 4, seed=42, epoch=0)
    assert [len(b) for b in batches] == [4, 4, 2]
    assert sorted(_ids(batches)) == sorted(r["id"] for r in ROWS)


def test_same_seed_same_order_new_epoch_new_order():
    assert _ids(make_batches(ROWS, 4, 42, 0)) == _ids(make_batches(ROWS, 4, 42, 0))
    assert _ids(make_batches(ROWS, 4, 42, 0)) != _ids(make_batches(ROWS, 4, 42, 1))

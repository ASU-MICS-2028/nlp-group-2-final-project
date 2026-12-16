"""Tests for manifest.server_index with the dataset viewer API faked (no network)."""

import pytest

from manifest import server_index as s


def fake_rows(total):
    def get_json(endpoint, **params):
        start, n = params["offset"], params["length"]
        rows = [{"row_idx": i, "row": {c: (f" {c}{i} " if c != "duration" else 1.5) for c in s.COLUMNS if c != "row_idx"}}
                for i in range(start, min(start + n, total))]
        return {"num_rows_total": total, "rows": rows}
    return get_json


def test_fetch_split_pages_and_strips(monkeypatch):
    monkeypatch.setattr(s, "get_json", fake_rows(250))
    rows = s.fetch_split("dev")
    assert len(rows) == 250 and rows[249]["row_idx"] == 249 and rows[0]["accent"] == "accent0"


def test_fetch_split_fails_loudly_on_missing_rows(monkeypatch):
    def short(endpoint, **params):
        out = fake_rows(250)(endpoint, **params)
        if params["offset"] == 100:
            out["rows"] = out["rows"][:50]
        return out
    monkeypatch.setattr(s, "get_json", short)
    with pytest.raises(ValueError, match="got 200 rows"):
        s.fetch_split("dev")

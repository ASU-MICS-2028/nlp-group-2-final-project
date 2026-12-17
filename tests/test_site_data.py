"""Tests for src/demo/site_data.py: the website's numbers are parsed from evidence files, never typed by hand."""

import json

import pytest

from demo import site_data as sd

V4 = """# V4
## All scripts

| setting | unverifiable counts as | TP | FP | FN | TN | precision | recall | F1 | unverifiable (true / planted) |
|---|---|---|---|---|---|---|---|---|---|
| a | pass | 10 | 0 | 37 | 84 | 1.000 | 0.213 | 0.351 | 0 / 0 |
| a+b | pass | 42 | 1 | 5 | 83 | 0.977 | 0.894 | 0.933 | 26 / 3 |

## Dev
"""
X3 = """# header
target WER | items | facts readable (gold) | still readable | survival [95% CI] | not checkable
---|---|---|---|---|---
0.00 | 30 | 201 | 201 | 1.0000 [1.0000, 1.0000] | 171
0.10 | 30 | 201 | 158 | 0.7861 [0.7356, 0.8341] | 171
"""
E1 = """# E1
Clip-id fingerprint (sha256 of sorted ids, first 16 hex): `736a43bc49a91110`

| group | accents | domain | clips | speakers | minutes | train clips |
|---|---|---|---|---|---|---|
| ghana | twi | clinical | 76 | 9 | 12.1 | 1037 / 639 |
| **total** | | | **76** | 9 | 12.1 | |
"""


def test_grounding_rows():
    rows = sd.grounding(V4)
    assert len(rows) == 2 and rows[1]["recall"] == 0.894 and rows[1]["fp"] == 1 and rows[1]["unverifiable"] == "26 / 3"


def test_survival_rows_with_ci():
    rows = sd.survival(X3)
    assert rows[1] == {"wer": 0.1, "facts": 201, "still_readable": 158, "survival": 0.7861, "ci_low": 0.7356, "ci_high": 0.8341}


def test_test_set_skips_total_and_reads_fingerprint():
    ts = sd.test_set(E1)
    assert ts["fingerprint"] == "736a43bc49a91110" and [g["group"] for g in ts["groups"]] == ["ghana"]


def test_missing_table_fails_loudly():
    with pytest.raises(ValueError):
        sd.grounding("# nothing here")
    with pytest.raises(ValueError):
        sd.survival("no rows")


def test_build_records_sources_and_skips_missing_inputs(tmp_path):
    (tmp_path / "v4-grounding-planted.md").write_text(V4)
    ex = tmp_path / "examples.json"
    ex.write_text(json.dumps({"scripts": {"c01": {"turns": [{"turn_id": 1}]}}, "notes": [{"id": "c01-reference"}]}))
    data = sd.build(tmp_path / "v4-grounding-planted.md", None, None, ex)
    assert data["sources"] == {"grounding": "evidence/v4-grounding-planted.md", "example": "web/public/data/examples.json"}
    assert "survival" not in data


def test_site_files_agree_with_each_other():
    """The committed site data must load, and every example sentence must cite turns that exist."""
    from pathlib import Path
    site = Path(__file__).resolve().parents[1] / "web" / "public"
    results = json.loads((site / "data" / "results.json").read_text(encoding="utf-8"))
    examples = json.loads((site / "data" / "examples.json").read_text(encoding="utf-8"))
    for item in examples["notes"]:
        ids = {t["turn_id"] for t in examples["scripts"][item["consultation_id"]]["turns"]}
        assert all(set(s["supported_by"]) <= ids for s in item["note"]), item["id"]
        assert sum(s["planted"] for s in item["note"]) == (0 if item["error_type"] == "none" else 1)
    assert len(examples["scripts"]) == 10 and len(examples["notes"]) == 57
    assert {"grounding", "survival", "test_set"} <= set(results)


def test_every_page_links_every_other_page_and_its_scripts_exist():
    from pathlib import Path
    import re
    site = Path(__file__).resolve().parents[1] / "web" / "public"
    pages = ["index.html", "how-it-works.html", "explore.html", "results.html", "about.html", "try.html"]
    for page in pages:
        html = (site / page).read_text(encoding="utf-8")
        for other in pages:
            assert f'href="{other}"' in html, (page, other)
        for src in re.findall(r'<script src="([^"]+)"', html):
            assert (site / src).exists(), (page, src)


def test_survival_reads_only_the_first_table():
    text = X3 + "\n## E3 mix\ntarget WER | items | facts readable (gold) | still readable | survival [95% CI] | not checkable\n---|---|---|---|---|---\n0.28 | 30 | 201 | 121 | 0.6020 [0.5477, 0.6536] | 171\n"
    assert all(r["wer"] != 0.28 for r in sd.survival(text))

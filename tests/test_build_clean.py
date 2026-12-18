"""Tests for report/build_clean.py: the PDF source has no draft text and every heading is a real heading."""

import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("build_clean", Path(__file__).resolve().parents[1] / "report" / "build_clean.py")
bc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bc)


def test_heading_glued_to_a_paragraph_gets_a_blank_line():
    out = bc.clean("Some text that ends here.\n## 3.4 Twi ASR\nNext paragraph.\n")
    assert "here.\n\n## 3.4 Twi ASR\n\nNext" in out


def test_list_after_a_line_gets_a_blank_line_but_list_items_stay_together():
    out = bc.clean("Links:\n- one\n- two\n")
    assert out == "Links:\n\n- one\n- two\n"


def test_working_notes_are_dropped_and_figure_1_uses_the_png():
    src = ("# Title\n\nOwner: Nana · Status: draft\n\nEvery claim cites a source we read.\n\n"
           "*Draft 1 (2026-12-17), checked by: nobody yet.*\n\nFor page 1 of the PDF (under the title):\n- Code: x\n\n"
           "![Figure 1.](../figures/fig1-pipeline.svg)\n")
    out = bc.clean(src)
    for gone in ("Owner:", "Every claim", "checked by", "For page 1", ".svg"):
        assert gone not in out
    assert "- Code: x" in out and "fig1-pipeline.png" in out

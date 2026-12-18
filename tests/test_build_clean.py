"""report/build_clean.py: draft notes go, and every heading stays a heading (blank line above it)."""
import importlib.util
import re
from pathlib import Path

spec = importlib.util.spec_from_file_location("build_clean", Path(__file__).parents[1] / "report" / "build_clean.py")
build_clean = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build_clean)


def test_heading_after_dropped_draft_label_gets_blank_line():
    text = "Some paragraph text.\n*Draft 1 (2026-12-17), checked by: nobody yet.*\n## 3.3 English ASR\nBody.\n"
    out = build_clean.clean(text)
    assert "checked by" not in out
    assert "Some paragraph text.\n\n## 3.3 English ASR" in out


def test_heading_directly_after_paragraph_gets_blank_line():
    out = build_clean.clean("Para line.\n## Next\ntext\n")
    assert "Para line.\n\n## Next" in out


def test_sections_on_main_have_no_glued_headings():
    for f in sorted(build_clean.SECTIONS.glob("*.md")):
        lines = build_clean.clean(f.read_text(encoding="utf-8")).split("\n")
        for i, line in enumerate(lines[1:], 1):
            if re.match(r"#{1,6} ", line):
                assert lines[i - 1].strip() == "", f"{f.name}: heading glued to the line above: {line}"


def test_page1_note_dropped_and_title_from_readme():
    assert "For page 1" not in build_clean.clean("For page 1 of the PDF (under the title):\n- Code: x\n")
    block = build_clean.title_block()
    assert block.startswith("---\ntitle: \"Ayamra Bilingual Notes")
    assert "Group 2" in block

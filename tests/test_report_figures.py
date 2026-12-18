"""report/figures holds a copy of every table and figure in the report; these tests keep the copies in step."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "report" / "figures"
SECTIONS = ROOT / "report" / "sections"

# table file -> section file it appears in
TABLES = {
    "tab1-english-wer.md": "03-solution-evaluation.md",
    "tab2-twi-asr.md": "03-solution-evaluation.md",
    "tab3-grounding-planted.md": "03-solution-evaluation.md",
    "tab4-fairness-groups.md": "03-solution-evaluation.md",
    "tab5-error-propagation.md": "03-solution-evaluation.md",
}


def table_lines(text: str) -> list[str]:
    return [line.rstrip() for line in text.replace("\r\n", "\n").split("\n") if line.startswith("|")]


@pytest.mark.parametrize("name, section", TABLES.items())
def test_table_matches_its_section(name, section):
    table = table_lines((FIG / name).read_text(encoding="utf-8"))
    assert table, f"{name} has no table"
    lines = table_lines((SECTIONS / section).read_text(encoding="utf-8"))
    if table[0] not in lines:
        pytest.skip(f"{section} does not contain {name} yet (its pull request is not merged)")
    start = lines.index(table[0])
    assert lines[start:start + len(table)] == table, f"{name} differs from the table in {section}: update one of them"


def test_every_table_file_is_listed():
    files = {p.name for p in FIG.glob("tab*.md")}
    assert files == set(TABLES), "add new table files to TABLES (and to report/figures/README.md)"


def test_figure_1_files_exist_and_svg_is_valid():
    svg = FIG / "fig1-pipeline.svg"
    root = ET.parse(svg).getroot()
    assert root.tag.endswith("svg") and root.get("viewBox")
    assert (FIG / "fig1-pipeline.mmd").read_text(encoding="utf-8").startswith("flowchart")
    assert (FIG / "fig1-pipeline.png").read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_readme_lists_every_file():
    readme = (FIG / "README.md").read_text(encoding="utf-8")
    for p in FIG.iterdir():
        if p.suffix in {".md", ".svg", ".png", ".mmd"} and p.name != "README.md":
            assert p.name in readme, f"{p.name} is not listed in report/figures/README.md"


def test_svg_and_mermaid_are_what_the_script_draws():
    """Edit report/figures/make_figures.py and re-run it; do not edit the SVG by hand."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("make_figures", FIG / "make_figures.py")
    mf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mf)
    assert (FIG / "fig1-pipeline.svg").read_text(encoding="utf-8") == mf.pipeline_svg()
    assert (FIG / "fig1-pipeline.mmd").read_text(encoding="utf-8") == mf.MERMAID


def test_figure_2_is_what_the_script_draws_from_the_evidence():
    """Figure 2 is drawn from evidence/v2-fairness.md by make_fig2_fairness.py; re-run it when the evidence changes."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("make_fig2_fairness", FIG / "make_fig2_fairness.py")
    mf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mf)
    data = mf.read_table(mf.EVIDENCE.read_text(encoding="utf-8"))
    assert data["zero-shot"]["ghana"][:3] == (0.3379, 0.2749, 0.4003)
    assert set(mf.ORDER) <= set(data["lora"])
    assert (FIG / "fig2-fairness.svg").read_text(encoding="utf-8") == mf.draw(data)
    assert (FIG / "fig2-fairness.png").read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"

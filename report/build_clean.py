"""Build one clean markdown file of the report for the PDF (Word, 11 pt Times).

In one sentence: it joins report/sections/*.md in order and drops the working notes (owner and status lines, the
"Every claim cites..." line, "Draft ... checked by" lines, HTML comments), so the PDF has no draft text.
Why here: the section files must keep their "checked by: nobody yet" labels (docs/team-workflow.md) but the
submitted report must not show them. The source files are never changed.

  python report/build_clean.py                 # writes report/build/report-clean.md and prints word counts
  cd report/build && pandoc report-clean.md -o report.docx   # then Word: Times New Roman 11 pt, export as PDF
The output starts with a title block (from the README title) and uses the PNG of Figure 1, because pandoc's Word
output cannot embed SVG without rsvg-convert. A blank line is put before every heading and list, otherwise pandoc
prints "## 3.3 ..." as plain text inside the paragraph above.
Words are counted without tables' separator rows, images and the "Sources" lists, a rough guide to length only:
the real page count needs the Word or PDF build.
"""
import re
import sys
from pathlib import Path

SECTIONS = Path(__file__).parent / "sections"
OUT = Path(__file__).parent / "build" / "report-clean.md"
TITLE = ('---\ntitle: "Ayamra Bilingual Notes: from doctor–patient speech to traceable English clinical notes"\n'
         'subtitle: "ICS554 Natural Language Processing, Final Project, Group 2 (Elise, Nana, Opei, Perfect)"\n---\n')
LIST = re.compile(r"^\s*([-*+]|\d+\.) ")


def spaced(text: str) -> str:
    """A blank line before every heading and before the first item of a list, and after every heading."""
    out: list[str] = []
    for line in text.split("\n"):
        prev = out[-1] if out else ""
        heading = re.match(r"#{1,6} ", line) is not None
        starts_list = LIST.match(line) is not None and LIST.match(prev) is None and not prev.startswith("|")
        if prev.strip() and (heading or starts_list):
            out.append("")
        out.append(line)
        if heading:
            out.append("")
    return "\n".join(out)


def clean(text: str) -> str:
    text = re.sub(r"<!--.*?-->\n?", "", text, flags=re.S)           # HTML comments
    out, skip = [], False
    for line in text.split("\n"):
        if line.startswith("Owner:"):                                  # owner/status block, up to a blank line
            skip = True
        if line.startswith("Every claim cites a source"):              # boilerplate paragraph, up to a blank line
            skip = True
        if skip:
            if line.strip() == "":
                skip = False
            continue
        if re.match(r"\*Draft \d.*checked by.*\*\s*$", line) or re.match(r"\*Draft \d", line):
            continue                                                   # italic draft label (may be one line)
        if line.startswith("For page 1 of the PDF"):                   # working note above the page-1 links
            continue
        out.append(line)
    text = "\n".join(out).replace("../figures/fig1-pipeline.svg", "../figures/fig1-pipeline.png")
    return re.sub(r"\n{3,}", "\n\n", spaced(text)).strip() + "\n"


def words(text: str) -> int:
    body = re.sub(r"!\[.*?\]\(.*?\)", "", text)                         # images (their captions are counted elsewhere)
    body = re.sub(r"^\|[-| :]+\|\s*$", "", body, flags=re.M)             # table separator rows
    return len(re.findall(r"\S+", body))


def main() -> int:
    parts, total = [], 0
    for f in sorted(SECTIONS.glob("*.md")):
        c = clean(f.read_text(encoding="utf-8"))
        parts.append(c)
        print(f"{f.name:34s} {words(c):5d} words")
        total += words(c)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(TITLE + "\n" + "\n".join(parts), encoding="utf-8")
    print(f"{'TOTAL':34s} {total:5d} words -> {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

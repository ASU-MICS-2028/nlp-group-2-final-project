"""Build one clean markdown file of the report for the PDF (Word, 11 pt Times).

In one sentence: it joins report/sections/*.md in order and drops the working notes (owner and status lines, the
"Every claim cites..." line, "Draft ... checked by" lines, HTML comments), so the PDF has no draft text.
Why here: the section files must keep their "checked by: nobody yet" labels (docs/team-workflow.md) but the
submitted report must not show them. The source files are never changed.

  python report/build_clean.py                 # writes report/build/report-clean.md and prints word counts
Words are counted without tables' separator rows, images and the "Sources" lists, a rough guide to length only:
the real page count needs the Word or PDF build.
"""
import re
import sys
from pathlib import Path

SECTIONS = Path(__file__).parent / "sections"
OUT = Path(__file__).parent / "build" / "report-clean.md"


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
        if line.startswith("For page 1 of the PDF"):                   # working note in 00-abstract-intro.md
            continue
        if re.match(r"\*Draft \d.*checked by.*\*\s*$", line) or re.match(r"\*Draft \d", line):
            continue                                                   # italic draft label (may be one line)
        if re.match(r"#{1,6} ", line) and out and out[-1].strip() != "":
            out.append("")                                             # Markdown needs a blank line before a heading,
        out.append(line)                                               # else it prints as "## ..." inside the paragraph
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip() + "\n"


def title_block() -> str:
    """Pandoc title block from the README's first heading, so page 1 carries the project title."""
    readme = (Path(__file__).parents[1] / "README.md").read_text(encoding="utf-8").split("\n")[0]
    title = re.sub(r"^#\s*", "", readme)
    title, _, course = title.partition(" (")
    course = course.rstrip(")") or "Final Project"
    return f'---\ntitle: "{title}"\nsubtitle: "{course}, Group 2 (Elise, Nana, Opei, Perfect)"\n---\n\n'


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
    OUT.write_text(title_block() + "\n\n".join(parts), encoding="utf-8")
    print(f"{'TOTAL':34s} {total:5d} words -> {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

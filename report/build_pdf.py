"""R3 / PDF: build the report PDF in the *ACL paper layout (two columns, Times 11 pt, A4, centred title block, one-column
abstract, captions below tables and figures, unnumbered References), from the checked text in report/sections/*.md.

  python report/build_pdf.py        # writes report/build/report-acl.html and report/build/report-acl.pdf
  python report/build_pdf.py --text-only   # same without figures and references: the length the brief counts (4-7 pages)

How: the text is cleaned by build_clean.clean (no draft labels), turned into HTML with the ACL measures below, and printed to
PDF by Chrome in headless mode (no LaTeX, no Word). The measures follow acl.sty: A4, 16 cm text width, two 7.7 cm columns with a
0.6 cm gap, 11 pt text on 13.6 pt lines, paragraphs indented 1 em with no extra space, 10 pt captions and references.
Section numbers are the ones typed in the Markdown, so every "see §3.3" in the text still points at the right place; the
Introduction is unnumbered for that reason. Short name "Nana" prints as "Isaac" to match the title block.
Needs Google Chrome (or Edge). pypdf is only used to print the page count when it is installed.
"""

from __future__ import annotations

import html
import importlib.util
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD = HERE / "build"

spec = importlib.util.spec_from_file_location("build_clean", HERE / "build_clean.py")
bc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bc)

TITLE = "Ayamra Bilingual Notes: from doctor–patient speech to traceable English clinical notes"
AUTHORS = ["Kobina Adzeyena Opei Junior", "Perfect Elorm Avugla", "Elise Oyilonye Kennedy-Angbo", "Isaac Ansah Amoah"]
AFFILIATION = "Group 2, ICS4554 Natural Language Processing, Ashesi University"
SHORT_NAMES = {"Nana": "Isaac"}
BROWSERS = ["C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
            "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe", "/usr/bin/google-chrome", "/usr/bin/chromium"]

CSS = """
@page { size: A4; margin: 2.5cm 2.5cm 2.5cm 2.5cm; @bottom-center { content: counter(page); font: 11pt 'Times New Roman', Times, serif; } }
html { font: 11pt/13.6pt 'Times New Roman', Times, serif; hyphens: auto; }
body { margin: 0; text-align: justify; }
.titleblock { text-align: center; margin: 0 0 18pt; }
.titleblock h1 { font-size: 15pt; line-height: 17pt; font-weight: 700; margin: 0 0 14pt; }
.authors { display: flex; flex-wrap: wrap; justify-content: center; column-gap: 28pt; row-gap: 4pt; font-weight: 700; font-size: 12pt; }
.affil { margin-top: 10pt; font-size: 11pt; }
.links { margin-top: 2pt; font-size: 10pt; font-family: 'Courier New', monospace; }
.abstract { margin: 0 0.6cm 14pt; font-size: 10pt; line-height: 12pt; }
.abstract h2 { text-align: center; font-size: 12pt; margin: 0 0 6pt; }
.abstract p { margin: 0 0 4pt; text-indent: 0; }
.cols { column-count: 2; column-gap: 0.6cm; }
h2.sec { font-size: 13pt; line-height: 15pt; margin: 13pt 0 6pt; text-align: left; break-after: avoid; }
h3.sub { font-size: 11pt; line-height: 13.6pt; margin: 10pt 0 4pt; text-align: left; break-after: avoid; }
p { margin: 0; text-indent: 1em; orphans: 2; widows: 2; }
h2.sec + p, h3.sub + p, .noindent { text-indent: 0; }
ul { margin: 3pt 0 3pt 0; padding-left: 1.5em; }
li { margin: 0 0 2pt 0; text-align: justify; }
.float { break-inside: avoid; margin: 8pt 0; }
.float.wide { column-span: all; text-align: center; }
.float img { max-width: 100%; display: block; margin: 0 auto; }
.float.wide img { max-width: 92%; }
.float.fig2 img { max-width: 72%; }
.wide-note { column-span: all; text-indent: 0; margin-top: 10pt; font-size: 10pt; line-height: 12pt; }
td.num { white-space: nowrap; overflow-wrap: normal; word-break: keep-all; }
.caption { font-size: 10pt; line-height: 12pt; margin-top: 4pt; text-align: justify; text-indent: 0; }
table { border-collapse: collapse; width: 100%; font-size: 8.5pt; line-height: 10pt; text-align: left; border-top: 1.2pt solid #000; border-bottom: 1.2pt solid #000; }
th { border-bottom: 0.6pt solid #000; font-weight: 700; padding: 2pt 3pt; vertical-align: bottom; }
td { padding: 1.5pt 3pt; vertical-align: top; overflow-wrap: anywhere; }
.refs { font-size: 10pt; line-height: 12pt; }
.refs p { text-indent: -1em; padding-left: 1em; margin: 0 0 4pt; text-align: left; overflow-wrap: anywhere; }
code, .url { font-family: 'Courier New', monospace; font-size: 9.5pt; overflow-wrap: anywhere; }
"""


def inline(text: str) -> str:
    """Markdown inline text to HTML: escapes, links, code, bold, italics, curly quotes, minus signs."""
    for name, new in SHORT_NAMES.items():
        text = re.sub(rf"\b{name}\b", new, text)
    keep: list[str] = []

    def stash(h: str) -> str:
        keep.append(h)
        return f"\x00{len(keep) - 1}\x00"

    text = re.sub(r"`([^`]+)`", lambda m: stash("<code>" + html.escape(m.group(1)) + "</code>"), text)

    def url(m: re.Match) -> str:
        u = m.group(0).rstrip(".,;:)")
        return stash(f'<span class="url">{html.escape(u)}</span>') + m.group(0)[len(u):]

    text = re.sub(r"https?://[^\s)]+", url, text)
    text = html.escape(text, quote=False).replace("/", "/<wbr>")           # let long file paths wrap in a narrow column
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?![*\w])", r"<i>\1</i>", text)
    text = re.sub(r'"([^"]*)"', "“\\1”", text)
    text = re.sub(r"(?<![\w.])-(?=\d)", "−", text)
    return re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], text)


def strip_heading(level: int, title: str) -> str:
    return re.sub(r"\s+\((Perfect|Elise|Nana|Opei)\)$", "", title).strip()


def table(rows: list[str], caption: str) -> str:
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows if not re.match(r"^\|[-| :]+\|\s*$", r)]
    n = len(cells[0])
    head = "<tr>" + "".join(f"<th>{inline(c)}</th>" for c in cells[0]) + "</tr>"
    body = "".join("<tr>" + "".join((f'<td class="num">{inline(c).replace("<wbr>", "")}</td>' if len(c) <= 22 and re.search(r"\d", c) else f"<td>{inline(c)}</td>") for c in (row + [''] * (n - len(row)))) + "</tr>" for row in cells[1:])
    cap = ""
    if caption:
        m = re.match(r"Table (\d+)\.\s*(.*)", caption)
        cap = f'<div class="caption">Table {m.group(1)}: {inline(m.group(2))}</div>' if m else f'<div class="caption">{inline(caption)}</div>'
    cls = "float wide" if n >= 4 else "float"
    return f'<div class="{cls}"><table>{head}{body}</table>{cap}</div>'


def figure(alt: str, path: str) -> str:
    m = re.match(r"Figure (\d+)\.\s*(.*)", alt)
    cap = f"Figure {m.group(1)}: {inline(m.group(2))}" if m else inline(alt)
    src = (HERE / "sections" / path).resolve().as_uri()
    cls = "float wide" + (" fig1" if "fig1" in path else " fig2")
    return f'<div class="{cls}"><img src="{src}" alt="">' + f'<div class="caption">{cap}</div></div>'


def reference_key(item: str) -> tuple[str, str]:
    surname = re.match(r"[A-Za-zÀ-ÿ'’-]+(?: (?:Van|Ben|van|de) [A-Za-zÀ-ÿ'’-]+)?", item)
    year = re.search(r"\b(19|20)\d{2}\b", item)
    return (surname.group(0).lower() if surname else item[:20].lower(), year.group(0) if year else "")


WORKING_NOTE = re.compile(r"\s*\((?:reading list|added by [^)]*|§\d[^)]*|dataset card read [^)]*|verified in Prosit 3)\)")


def dedupe_references(refs: list[str]) -> list[str]:
    """One entry per paper (the fuller one), sorted alphabetically as ACL asks."""
    best: dict[tuple[str, str], str] = {}
    for r in refs:
        r = WORKING_NOTE.sub("", r)                                          # working labels are not part of a reference
        r = re.sub(r",? ?evidence/[^\s)]+", "", r)                            # nor are file paths inside the repository
        k = reference_key(r)
        if k not in best or len(r) > len(best[k]):
            best[k] = r
    return sorted(best.values(), key=lambda r: (*reference_key(r), r.lower()))


def convert(md: str) -> tuple[str, list[str], list[str], list[str]]:
    """Returns (body HTML, abstract paragraphs, reference items, page-1 links) from the cleaned Markdown of all sections."""
    lines = md.split("\n")
    body: list[str] = []
    abstract: list[str] = []
    links: list[str] = []
    refs: list[str] = []
    mode = "body"        # body | abstract | links | refs
    para: list[str] = []
    i = 0

    def flush() -> None:
        if para:
            text = " ".join(para)
            cls = ' class="wide-note"' if text.startswith("**AI declaration.**") else ""
            (abstract if mode == "abstract" else body).append(f"<p{cls}>" + inline(text) + "</p>")
            para.clear()

    while i < len(lines):
        line = lines[i]
        h = re.match(r"(#{1,3}) (.*)", line)
        if h:
            flush()
            level, title = len(h.group(1)), h.group(2).strip()
            if title.startswith("Sources for"):
                mode = "refs"
            elif level == 1 and title == "Abstract and introduction":
                mode = "links"
            elif level == 2 and title == "Abstract":
                mode = "abstract"
            else:
                mode = "body"
                tag = "h2 class=\"sec\"" if level == 1 or title == "Introduction" else "h3 class=\"sub\""
                if title != "AI declaration":                                  # the declaration is one run-in paragraph, no heading
                    body.append(f"<{tag}>{inline(strip_heading(level, title))}</{tag.split()[0]}>")
            i += 1
            continue
        if line.startswith("---") and i < 5 or line.startswith(("title:", "subtitle:")):
            i += 1
            continue
        if mode == "links":
            if line.startswith("- "):
                links.append(line[2:].strip())
            i += 1
            continue
        if mode == "refs":
            if line.startswith("- "):
                refs.append(line[2:].strip())
            elif line.startswith("  ") and refs:
                refs[-1] += " " + line.strip()
            i += 1
            continue
        if not line.strip():
            flush()
            i += 1
            continue
        if line.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(lines[i])
                i += 1
            j = i
            while j < len(lines) and not lines[j].strip():
                j += 1
            cap = ""
            if j < len(lines) and re.match(r"Table \d+\.", lines[j]):
                cap, i = lines[j], j + 1
            body.append(table(rows, cap))
            continue
        img = re.match(r"!?\[(.*)\]\((.*)\)\s*$", line)
        if img and line.startswith(("![", "[Figure")):
            flush()
            body.append(figure(img.group(1), img.group(2)))
            i += 1
            continue
        if line.startswith("- "):
            flush()
            items = []
            while i < len(lines) and (lines[i].startswith("- ") or (lines[i].startswith("  ") and items)):
                if lines[i].startswith("- "):
                    items.append(lines[i][2:].strip())
                else:
                    items[-1] += " " + lines[i].strip()
                i += 1
            body.append("<ul>" + "".join(f"<li>{inline(t)}</li>" for t in items) + "</ul>")
            continue
        if line.startswith("(Built from "):
            i += 1
            continue
        para.append(line.strip())
        i += 1
    flush()
    return "\n".join(body), abstract, refs, links


def build_html(text_only: bool = False) -> str:
    md = "\n".join(bc.clean(p.read_text(encoding="utf-8")) for p in sorted(bc.SECTIONS.glob("*.md")))
    body, abstract, refs, links = convert(md)
    if text_only:
        body = re.sub(r'<div class="float[^"]*"><img .*?</div></div>', '', body, flags=re.S)   # figures are not counted
        refs = []
    link_html = "<br>".join(inline(l.split(" (")[0]) for l in links)
    head = (f'<div class="titleblock"><h1>{inline(TITLE)}</h1><div class="authors">' + "".join(f"<span>{inline(a)}</span>" for a in AUTHORS) +
            f'</div><div class="affil">{inline(AFFILIATION)}</div><div class="links">{link_html}</div></div>')
    abs_html = '<div class="abstract"><h2>Abstract</h2>' + "".join(abstract) + "</div>"
    refs_html = '' if text_only else ('<h2 class="sec">References</h2><div class="refs">' + "".join(f"<p>{inline(r)}</p>" for r in dedupe_references(refs)) + "</div>")
    return (f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{html.escape(TITLE)}</title><style>{CSS}</style><body>'
            f'{head}{abs_html}<div class="cols">{body}{refs_html}</div></body></html>')


def main() -> int:
    BUILD.mkdir(exist_ok=True)
    text_only = "--text-only" in sys.argv          # the length the brief counts: no figures, no references
    name = "report-acl-text-only" if text_only else "report-acl"
    page, pdf = BUILD / f"{name}.html", BUILD / f"{name}.pdf"
    page.write_text(build_html(text_only), encoding="utf-8")
    browser = next((b for b in BROWSERS if Path(b).exists()), None)
    if browser is None:
        print("No Chrome or Edge found; open report-acl.html in a browser and print to PDF (A4, margins None, no headers).")
        return 1
    subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", page.as_uri()],
                   capture_output=True, timeout=180, check=False)
    print(f"wrote {page}\nwrote {pdf}")
    try:
        from pypdf import PdfReader
        print("pages:", len(PdfReader(str(pdf)).pages))
    except ImportError:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""R3 / PDF: build an editable Word version (report/build/report-acl.docx) of the report, in the same *ACL layout as the PDF.

  python report/build_docx.py

It reads the HTML that report/build_pdf.py makes from the checked section text, so the Word file always has the same words and
numbers as the PDF. Layout: A4, 2.5 cm margins, Times New Roman 11 pt on 13.6 pt lines, centred title block and one-column
abstract, then two columns; wide tables and figures sit in one-column bands; real Word headings, tables and captions so the text
is easy to edit; page numbers in the footer. Needs python-docx (pip install python-docx).
"""

from __future__ import annotations

import importlib.util
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("build_pdf", HERE / "build_pdf.py")
bp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bp)

FONT = "Times New Roman"
VOID = {"img", "wbr", "br", "meta"}


class Node:
    def __init__(self, tag: str, attrs: dict, parent: "Node | None" = None):
        self.tag, self.attrs, self.parent, self.children = tag, attrs, parent, []

    def cls(self) -> list[str]:
        return self.attrs.get("class", "").split()

    def text(self) -> str:
        return "".join(c if isinstance(c, str) else c.text() for c in self.children)


class Tree(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("root", {})
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        n = Node(tag, dict(attrs), self.cur)
        self.cur.children.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_endtag(self, tag):
        n = self.cur
        while n is not None and n.tag != tag:
            n = n.parent
        if n is not None and n.parent is not None:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.children.append(data)


def find(node: Node, tag: str, cls: str | None = None) -> list[Node]:
    out = []
    for c in node.children:
        if isinstance(c, Node):
            if c.tag == tag and (cls is None or cls in c.cls()):
                out.append(c)
            out += find(c, tag, cls)
    return out


def runs(par, node: Node, size: float | None = None, bold=False, italic=False, mono=False) -> None:
    for c in node.children:
        if isinstance(c, str):
            if c:
                r = par.add_run(c.replace("\n", " "))
                r.bold, r.italic = bold or None, italic or None
                r.font.name = "Courier New" if mono else FONT
                r._element.rPr.rFonts.set(qn("w:eastAsia"), r.font.name)
                if size:
                    r.font.size = Pt(size - 1 if mono else size)
        elif c.tag == "wbr":
            continue
        else:
            runs(par, c, size, bold or c.tag in ("b", "strong", "h1", "h2", "h3"), italic or c.tag in ("i", "em"),
                 mono or c.tag == "code" or "url" in c.cls())


def fmt(par, size=11, line=13.6, align=WD_ALIGN_PARAGRAPH.JUSTIFY, first=0.0, before=0, after=0, left=0.0, right=0.0, keep=False):
    pf = par.paragraph_format
    pf.alignment, pf.first_line_indent = align, Pt(first)
    pf.space_before, pf.space_after = Pt(before), Pt(after)
    pf.line_spacing_rule, pf.line_spacing = WD_LINE_SPACING.EXACTLY, Pt(line)
    pf.left_indent, pf.right_indent = Cm(left), Cm(right)
    pf.keep_with_next = keep
    pf.widow_control = True


def set_columns(section, n: int) -> None:
    sect = section._sectPr
    for old in sect.findall(qn("w:cols")):
        sect.remove(old)
    cols = OxmlElement("w:cols")
    cols.set(qn("w:num"), str(n))
    cols.set(qn("w:space"), "340")          # 0.6 cm gap, as in acl.sty
    sect.append(cols)


def new_band(doc, cols: int):
    sec = doc.add_section(WD_SECTION.CONTINUOUS)
    set_columns(sec, cols)
    return sec


def borders(table, header=True) -> None:
    tbl = table._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for edge, sz in (("top", 10), ("bottom", 10)):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single"); e.set(qn("w:sz"), str(sz)); e.set(qn("w:color"), "000000")
        b.append(e)
    tbl.append(b)
    if header:
        for cell in table.rows[0].cells:
            tcPr = cell._tc.get_or_add_tcPr()
            tb = OxmlElement("w:tcBorders")
            e = OxmlElement("w:bottom")
            e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:color"), "000000")
            tb.append(e); tcPr.append(tb)


def add_table(doc, node: Node, width_cm: float) -> None:
    rows = find(node, "tr")
    n = len(find(rows[0], "th")) or len(find(rows[0], "td"))
    t = doc.add_table(rows=len(rows), cols=n)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = True
    for i, r in enumerate(rows):
        cells = find(r, "th") + find(r, "td")
        for j, c in enumerate(cells[:n]):
            p = t.cell(i, j).paragraphs[0]
            runs(p, c, size=8.5, bold=(i == 0))
            fmt(p, size=8.5, line=10, align=WD_ALIGN_PARAGRAPH.LEFT)
    borders(t)
    gap = doc.add_paragraph()
    fmt(gap, size=4, line=4)


def add_picture(doc, node: Node, width_cm: float) -> None:
    img = find(node, "img")[0]
    src = img.attrs["src"]
    path = Path(re.sub(r"^file:///", "", src).replace("%20", " "))
    p = doc.add_paragraph()
    fmt(p, align=WD_ALIGN_PARAGRAPH.CENTER, line=12, keep=True)
    p.add_run().add_picture(str(path), width=Cm(width_cm))


def caption(doc, node: Node) -> None:
    p = doc.add_paragraph()
    runs(p, node, size=10)
    fmt(p, size=10, line=12, before=3, after=8)


def footer_page_number(section) -> None:
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run()
    for kind, text in (("begin", None), (None, "PAGE"), ("end", None)):
        if kind:
            el = OxmlElement("w:fldChar"); el.set(qn("w:fldCharType"), kind)
        else:
            el = OxmlElement("w:instrText"); el.set(qn("xml:space"), "preserve"); el.text = text
        r._r.append(el)
    r.font.name, r.font.size = FONT, Pt(11)


def build(out: Path) -> None:
    tree = Tree()
    tree.feed(bp.build_html())
    body = find(tree.root, "body")[0]
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name, st.font.size = FONT, Pt(11)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.5)
    sec.top_margin = sec.bottom_margin = Cm(2.5)
    footer_page_number(sec)
    set_columns(sec, 1)

    tb = find(body, "div", "titleblock")[0]
    t = doc.add_paragraph(); runs(t, find(tb, "h1")[0], size=15, bold=True); fmt(t, size=15, line=17, align=WD_ALIGN_PARAGRAPH.CENTER, after=10)
    a = doc.add_paragraph(); fmt(a, size=12, line=15, align=WD_ALIGN_PARAGRAPH.CENTER)
    names = [x.text() for x in find(find(tb, "div", "authors")[0], "span")]
    a.add_run("    ".join(names)).bold = True
    for cls, size in (("affil", 11), ("links", 10)):
        for part in find(tb, "div", cls):
            p = doc.add_paragraph()
            runs(p, part, size=size, mono=(cls == "links"))
            fmt(p, size=size, line=size + 3, align=WD_ALIGN_PARAGRAPH.CENTER, before=6 if cls == "affil" else 0)
    abs_node = find(body, "div", "abstract")[0]
    h = doc.add_paragraph(); h.add_run("Abstract").bold = True; fmt(h, size=12, line=15, align=WD_ALIGN_PARAGRAPH.CENTER, before=14, after=4)
    for p_node in find(abs_node, "p"):
        p = doc.add_paragraph(); runs(p, p_node, size=10); fmt(p, size=10, line=12, left=0.6, right=0.6, after=8)

    new_band(doc, 2)
    cols_div = find(body, "div", "cols")[0]
    for node in [c for c in cols_div.children if isinstance(c, Node)]:
        cl = node.cls()
        if node.tag == "h2":
            p = doc.add_paragraph(style="Heading 1"); runs(p, node, size=13, bold=True)
            fmt(p, size=13, line=15, align=WD_ALIGN_PARAGRAPH.LEFT, before=12, after=6, keep=True)
        elif node.tag == "h3":
            p = doc.add_paragraph(style="Heading 2"); runs(p, node, size=11, bold=True)
            fmt(p, size=11, line=13.6, align=WD_ALIGN_PARAGRAPH.LEFT, before=9, after=4, keep=True)
        elif node.tag == "p" and "wide-note" in cl:
            new_band(doc, 1)
            p = doc.add_paragraph(); runs(p, node, size=10); fmt(p, size=10, line=12, before=8, after=6)
            new_band(doc, 2)
        elif node.tag == "p":
            p = doc.add_paragraph(); runs(p, node, size=11); fmt(p, first=11)
        elif node.tag == "ul":
            for li in find(node, "li"):
                p = doc.add_paragraph(style="List Bullet"); runs(p, li, size=11); fmt(p, line=13.6, after=2, left=0.6)
        elif node.tag == "div" and "float" in cl:
            wide = "wide" in cl
            if wide:
                new_band(doc, 1)
            if find(node, "table"):
                add_table(doc, node, 16 if wide else 7.7)
            elif find(node, "img"):
                add_picture(doc, node, 14.4 if "fig1" in cl else (11.5 if wide else 7.4))
            for c in find(node, "div", "caption"):
                caption(doc, c)
            if wide:
                new_band(doc, 2)
        elif node.tag == "div" and "refs" in cl:
            for r in find(node, "p"):
                p = doc.add_paragraph(); runs(p, r, size=10)
                fmt(p, size=10, line=12, align=WD_ALIGN_PARAGRAPH.LEFT, after=4, left=0.5, first=-14)
    out.parent.mkdir(exist_ok=True)
    doc.save(str(out))


if __name__ == "__main__":
    target = HERE / "build" / "report-acl.docx"
    build(target)
    print(f"wrote {target}")
    sys.exit(0)

"""DOCX helpers for the v2 manuscript package (python-docx).

Kept deliberately small: styles, numbered headings, equation images rendered
with matplotlib mathtext (so equations are vector-quality PNGs rather than
plain text), tables with repeating header rows, and figure blocks.
"""
from __future__ import annotations

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BODY_FONT = "Times New Roman"
PAGE_W = 21.0
MARGIN = 2.5
TEXT_W = PAGE_W - 2 * MARGIN      # 16.0 cm


# --------------------------------------------------------------------- document
def new_document(body_pt=11, line_spacing=1.5):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(29.7)
    sec.page_height = Cm(21.0)
    sec.orientation = 1  # landscape? no -> set explicitly below
    # A4 portrait
    sec.orientation = 0
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    for attr in ("top_margin", "bottom_margin"):
        setattr(sec, attr, Cm(MARGIN))
    sec.left_margin = Cm(MARGIN)
    sec.right_margin = Cm(MARGIN)

    st = doc.styles["Normal"]
    st.font.name = BODY_FONT
    st.font.size = Pt(body_pt)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
    pf = st.paragraph_format
    pf.line_spacing = line_spacing
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    add_page_numbers(sec)
    return doc


def add_page_numbers(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    for instr in ("begin", "PAGE", "end"):
        el = OxmlElement("w:fldChar") if instr != "PAGE" else OxmlElement("w:instrText")
        if instr == "PAGE":
            el.set(qn("xml:space"), "preserve")
            el.text = " PAGE "
        else:
            el.set(qn("w:fldCharType"), instr)
        run._r.append(el)
    p.style.font.size = Pt(9)


# ------------------------------------------------------------------- paragraphs
def h1(doc, text, page_break=False):
    p = doc.add_paragraph()
    if page_break:
        p.paragraph_format.page_break_before = True
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(12.5)
    return p


def h2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.italic = False
    r.font.size = Pt(11)
    return p


def h3(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.italic = True
    r.font.size = Pt(11)
    return p


def para(doc, text="", first_indent=0.0, space_after=6, italic=False,
         align="justify", size=None, bold=False, keep_with_next=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_after = Pt(space_after)
    pf.first_line_indent = Cm(first_indent)
    pf.keep_with_next = keep_with_next
    pf.alignment = {"justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
                    "center": WD_ALIGN_PARAGRAPH.CENTER,
                    "left": WD_ALIGN_PARAGRAPH.LEFT}[align]
    if text:
        add_rich(p, text, italic=italic, bold=bold, size=size)
    return p


_SUB_RE = __import__("re").compile(r"([A-Za-z\u0370-\u03ff0-9]+)_([A-Za-z_]+)")


def _add_token(p, text, bold=False, italic=False, size=None):
    """Emit runs, converting x_y into an italic x with a subscript y."""
    import re
    pos = 0
    for m in _SUB_RE.finditer(text):
        if m.start() > pos:
            _run(p, text[pos:m.start()], bold, italic, size)
        _run(p, m.group(1), bold, True, size)
        _run(p, m.group(2), bold, True, size, subscript=True)
        pos = m.end()
    if pos < len(text):
        _run(p, text[pos:], bold, italic, size)


def _run(p, text, bold=False, italic=False, size=None, subscript=False):
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    if subscript:
        r.font.subscript = True
    if size:
        r.font.size = Pt(size)
    return r


def add_rich(p, text, italic=False, bold=False, size=None):
    """Add text, honouring *italic*, **bold** and subscript markers (x_y)."""
    import re
    tokens = re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text)
    for tok in tokens:
        if not tok:
            continue
        b, i = bold, italic
        if tok.startswith("**") and tok.endswith("**") and len(tok) > 4:
            tok, b = tok[2:-2], True
        elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
            tok, i = tok[1:-1], True
        _add_token(p, tok, b, i, size)
    return p


def bullets(doc, items, size=None):
    for it in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.25
        p.paragraph_format.left_indent = Cm(0.7)
        add_rich(p, it, size=size)


# ------------------------------------------------------------------- equations
_EQ_CACHE = {}


def render_eq(tex, outdir, name, fontsize=13, dpi=400):
    """Render a (possibly multi-line) mathtext string to a transparent PNG."""
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, f"{name}.png")
    if path in _EQ_CACHE:
        return path
    lines = tex.split("\n")
    fig = plt.figure(figsize=(0.01, 0.01))
    txt = fig.text(0, 0, "\n".join(f"${ln}$" if not ln.startswith("$") else ln
                                  for ln in lines),
                   fontsize=fontsize, color="black", linespacing=1.7)
    fig.savefig(path, dpi=dpi, transparent=True,
                bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    _EQ_CACHE[path] = True
    return path


def eq(doc, tex, number, outdir, name=None, max_width=TEXT_W - 2.2):
    """Numbered display equation: centred image with the number at the margin."""
    path = render_eq(tex, outdir, name or f"eq{number}")
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(4)
    pf.space_after = Pt(6)
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf.tab_stops.add_tab_stop(Cm(TEXT_W / 2), WD_TAB_ALIGNMENT.CENTER)
    pf.tab_stops.add_tab_stop(Cm(TEXT_W), WD_TAB_ALIGNMENT.RIGHT)
    p.add_run("\t")
    run = p.add_run()
    run.add_picture(path, width=Cm(min(max_width, _img_width_cm(path))))
    p.add_run(f"\t({number})")
    return p


def _img_width_cm(path):
    from PIL import Image
    with Image.open(path) as im:
        w, h = im.size
    return w / 400 * 2.54


# ---------------------------------------------------------------------- figure
def figure(doc, path, caption, width_cm=TEXT_W, space_after=10, page_break=False):
    p = doc.add_paragraph()
    if page_break:
        p.paragraph_format.page_break_before = True
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(path, width=Cm(width_cm))
    cap = doc.add_paragraph()
    cap.paragraph_format.space_after = Pt(space_after)
    cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    cap.paragraph_format.line_spacing = 1.0
    add_rich(cap, caption, size=9)
    return cap


# ----------------------------------------------------------------------- table
def _shade(cell, hexcolor="F2F2F2"):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor)
    tcPr.append(shd)


def _repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    trPr.append(el)
    cant = OxmlElement("w:cantSplit")
    trPr.append(cant)


def _cell_text(cell, text, bold=False, size=8.5, align="left", italic=False):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(1.5)
    p.paragraph_format.space_after = Pt(1.5)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.alignment = {"left": WD_ALIGN_PARAGRAPH.LEFT,
                                    "center": WD_ALIGN_PARAGRAPH.CENTER,
                                    "right": WD_ALIGN_PARAGRAPH.RIGHT}[align]
    add_rich(p, str(text), bold=bold, italic=italic, size=size)


def table(doc, caption, headers, rows, widths_cm, size=8.5, align=None,
          note=None, keep_together=False, page_break=False):
    """Caption above table (kept with it), repeating header row, fixed widths."""
    cap = doc.add_paragraph()
    if page_break:
        cap.paragraph_format.page_break_before = True
    cap.paragraph_format.space_before = Pt(10)
    cap.paragraph_format.space_after = Pt(3)
    cap.paragraph_format.keep_with_next = True
    cap.paragraph_format.line_spacing = 1.0
    add_rich(cap, caption, size=9)

    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    scale = TEXT_W / sum(widths_cm)
    widths_cm = [w * scale for w in widths_cm]

    hdr = t.rows[0]
    _repeat_header(hdr)
    for i, htxt in enumerate(headers):
        _cell_text(hdr.cells[i], htxt, bold=True, size=size, align="center")
        _shade(hdr.cells[i])

    for r in rows:
        cells = t.add_row().cells
        for i, val in enumerate(r):
            a = "left" if (align is None and i == 0) else (
                align[i] if align else "center")
            _cell_text(cells[i], val, size=size, align=a)

    for row in t.rows:
        for i, c in enumerate(row.cells):
            c.width = Cm(widths_cm[i])
    if keep_together:
        for row in t.rows:
            trPr = row._tr.get_or_add_trPr()
            trPr.append(OxmlElement("w:cantSplit"))
        # keep the whole table on one page: every row but the last is glued to the next
        for row in t.rows[:-1]:
            for c in row.cells:
                for p in c.paragraphs:
                    p.paragraph_format.keep_with_next = True

    if note:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(10)
        p.paragraph_format.line_spacing = 1.0
        add_rich(p, note, size=8, italic=True)
    return t

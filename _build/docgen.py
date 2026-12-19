"""Shared helpers for generating the CICS 723 Word documents (python-docx)."""
import re
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

NAVY = RGBColor(0x1F, 0x38, 0x64)
FONT = "Calibri"

TOKEN = re.compile(r"(\*\*.+?\*\*|\*.+?\*|_\{.+?\}|\^\{.+?\}|`.+?`)")


def add_runs(par, text, size=None, color=None, bold=False):
    """Add text with light inline markup: **bold**, *italic*, _{sub}, ^{sup}, `code`."""
    for part in TOKEN.split(text):
        if not part:
            continue
        kw = {}
        if part.startswith("**"):
            run = par.add_run(part[2:-2]); run.bold = True
        elif part.startswith("_{"):
            run = par.add_run(part[2:-1]); run.font.subscript = True
        elif part.startswith("^{"):
            run = par.add_run(part[2:-1]); run.font.superscript = True
        elif part.startswith("`"):
            run = par.add_run(part[1:-1]); run.font.name = "Consolas"
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
        elif part.startswith("*"):
            run = par.add_run(part[1:-1]); run.italic = True
        else:
            run = par.add_run(part)
        if bold:
            run.bold = True
        if size:
            run.font.size = Pt(size)
        if color is not None:
            run.font.color.rgb = color
    return par


def new_document(body_size=10.5, margins_cm=2.0, header_text=None):
    doc = Document()
    sec = doc.sections[0]
    sec.page_height = Cm(29.7); sec.page_width = Cm(21.0)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, side, Cm(margins_cm))
    sec.header_distance = Cm(1.0); sec.footer_distance = Cm(1.0)
    st = doc.styles["Normal"]
    st.font.name = FONT; st.font.size = Pt(body_size)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    pf = st.paragraph_format
    pf.space_before = Pt(0); pf.space_after = Pt(4); pf.line_spacing = 1.08
    for lvl, size in ((1, 12.5), (2, 11), (3, 10.5)):
        h = doc.styles[f"Heading {lvl}"]
        h.font.name = FONT; h.font.size = Pt(size); h.font.bold = True
        h.font.color.rgb = NAVY; h.font.italic = False
        h.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        rf = h.element.rPr.rFonts
        rf.set(qn("w:ascii"), FONT); rf.set(qn("w:hAnsi"), FONT)
        h.paragraph_format.space_before = Pt(8 if lvl == 1 else 6)
        h.paragraph_format.space_after = Pt(3)
        h.paragraph_format.keep_with_next = True
    # footer: header text + page number
    footer = sec.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if header_text:
        r = footer.add_run(header_text + "  •  Page "); r.font.size = Pt(8.5); r.font.color.rgb = NAVY
    _page_field(footer)
    return doc


def _page_field(par):
    run = par.add_run(); run.font.size = Pt(8.5); run.font.color.rgb = NAVY
    for tag, text in (("begin", None), (None, "PAGE"), ("end", None)):
        if tag:
            el = OxmlElement("w:fldChar"); el.set(qn("w:fldCharType"), tag)
        else:
            el = OxmlElement("w:instrText"); el.set(qn("xml:space"), "preserve"); el.text = text
        run._r.append(el)


def para(doc, text, size=None, align=None, after=None, before=None, italic=False, indent_cm=None, keep=False):
    p = doc.add_paragraph()
    add_runs(p, text, size=size)
    if italic:
        for r in p.runs:
            r.italic = True
    if align == "center":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == "justify":
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    if before is not None:
        p.paragraph_format.space_before = Pt(before)
    if indent_cm is not None:
        p.paragraph_format.left_indent = Cm(indent_cm)
    if keep:
        p.paragraph_format.keep_with_next = True
    return p


def bullet(doc, text, size=None, level=0, style="List Bullet"):
    p = doc.add_paragraph(style=style if level == 0 else f"{style} 2")
    add_runs(p, text, size=size)
    p.paragraph_format.space_after = Pt(2)
    return p


def hanging(doc, text, size=None):
    """APA reference entry with 1.27 cm hanging indent."""
    p = doc.add_paragraph()
    add_runs(p, text, size=size)
    p.paragraph_format.left_indent = Cm(1.27)
    p.paragraph_format.first_line_indent = Cm(-1.27)
    p.paragraph_format.space_after = Pt(3)
    return p


def _shade(cell, hex_fill):
    tcPr = cell._element.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def _cell_margins(table, top=40, bottom=40, left=70, right=70):
    tblPr = table._element.tblPr
    mar = OxmlElement("w:tblCellMar")
    for k, v in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        el = OxmlElement(f"w:{k}"); el.set(qn("w:w"), str(v)); el.set(qn("w:type"), "dxa"); mar.append(el)
    tblPr.append(mar)


def code_block(doc, lines, size=9, title=None):
    """Monospace pseudocode in a shaded single-cell table."""
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.rows[0].cells[0]
    _shade(c, "F4F6FA")
    c.width = Cm(15.5)
    first = True
    if title:
        p = c.paragraphs[0]; first = False
        r = p.add_run(title); r.bold = True; r.font.size = Pt(size); r.font.color.rgb = NAVY
        p.paragraph_format.space_after = Pt(2)
    for line in lines:
        p = c.paragraphs[0] if first else c.add_paragraph()
        first = False
        r = p.add_run(line if line else " ")
        r.font.name = "Consolas"; r.font.size = Pt(size)
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
        p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.0
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def figure(doc, path, caption, width_cm=15.5):
    from docx.shared import Cm as _Cm
    doc.add_picture(str(path), width=_Cm(width_cm))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.paragraphs[-1].paragraph_format.keep_with_next = True
    p = doc.add_paragraph()
    add_runs(p, caption, size=9)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in p.runs:
        r.italic = True
    p.paragraph_format.space_after = Pt(8)


def table(doc, header, rows, widths_cm, size=9, header_fill="1F3864", zebra="EEF2F8"):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    _cell_margins(t)
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]
        c.text = ""
        p = c.paragraphs[0]
        add_runs(p, h, size=size, color=RGBColor(0xFF, 0xFF, 0xFF), bold=True)
        p.paragraph_format.space_after = Pt(0)
        _shade(c, header_fill)
    # repeat header row on page break
    trPr = t.rows[0]._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trPr.append(th)
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, val in enumerate(row):
            c = cells[i]
            c.text = ""
            lines = str(val).split("\n")
            for li, line in enumerate(lines):
                p = c.paragraphs[0] if li == 0 else c.add_paragraph()
                add_runs(p, line, size=size)
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.0
            if zebra and ri % 2 == 1:
                _shade(c, zebra)
    for row in t.rows:
        # prevent rows splitting across pages
        trPr = row._tr.get_or_add_trPr()
        cs = OxmlElement("w:cantSplit"); cs.set(qn("w:val"), "true"); trPr.append(cs)
        for i, w in enumerate(widths_cm):
            row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t

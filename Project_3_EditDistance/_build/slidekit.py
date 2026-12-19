"""Small python-pptx toolkit for the defence decks (same look as project 1)."""
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Cm, Pt

NAVY = RGBColor(0x1F, 0x38, 0x64)
TEAL = RGBColor(0x2A, 0x9D, 0x8F)
CORAL = RGBColor(0xE7, 0x6F, 0x51)
GREY = RGBColor(0x55, 0x5F, 0x6D)
LIGHT = RGBColor(0xEE, 0xF2, 0xF8)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
PALE = RGBColor(0xBF, 0xD7, 0xEA)
FONT = "Calibri"


class Deck:
    def __init__(self, footer):
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = Cm(33.867), Cm(19.05)
        self.W, self.H = self.prs.slide_width, self.prs.slide_height
        self.blank = self.prs.slide_layouts[6]
        self.n = 0
        self.footer = footer

    # -------------------------------------------------------------- text helpers
    @staticmethod
    def run(p, text, size, bold=False, color=None, italic=False, font=FONT):
        r = p.add_run(); r.text = text
        r.font.size = Pt(size); r.font.bold = bold; r.font.italic = italic; r.font.name = font
        if color is not None:
            r.font.color.rgb = color
        return r

    def rich(self, p, text, size, color=GREY, base_bold=False):
        for i, part in enumerate(text.split("**")):
            if part:
                self.run(p, part, size, bold=base_bold or (i % 2 == 1), color=NAVY if i % 2 == 1 else color)

    def textbox(self, s, x, y, w, h, lines, size=18, color=GREY, bullets=True, spacing=6, anchor=MSO_ANCHOR.TOP, align=None):
        tb = s.shapes.add_textbox(x, y, w, h)
        tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
        tf.margin_left = tf.margin_right = Cm(0.2)
        for i, line in enumerate(lines):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            lvl = 0
            if line.startswith("  - "):
                lvl, line = 1, line[4:]
            self.rich(p, (("•  " if lvl == 0 else "–  ") + line) if bullets and line else line, size - 2 * lvl, color)
            p.space_after = Pt(spacing)
            if align:
                p.alignment = align
        return tb

    def slide(self, title, notes, kicker=None):
        self.n += 1
        s = self.prs.slides.add_slide(self.blank)
        bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, self.W, Cm(2.6))
        bar.fill.solid(); bar.fill.fore_color.rgb = NAVY; bar.line.fill.background()
        tb = s.shapes.add_textbox(Cm(1.2), Cm(0.35), self.W - Cm(6), Cm(2))
        tf = tb.text_frame; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        self.run(tf.paragraphs[0], title, 28, True, WHITE)
        if kicker:
            kb = s.shapes.add_textbox(self.W - Cm(9.5), Cm(0.6), Cm(8.5), Cm(1.4))
            kp = kb.text_frame.paragraphs[0]; kp.alignment = PP_ALIGN.RIGHT
            self.run(kp, kicker, 13, False, PALE)
        ft = s.shapes.add_textbox(Cm(1.2), self.H - Cm(1.1), self.W - Cm(2.4), Cm(0.8))
        self.run(ft.text_frame.paragraphs[0], self.footer, 10, color=GREY)
        nb = s.shapes.add_textbox(self.W - Cm(3), self.H - Cm(1.1), Cm(2), Cm(0.8))
        pp = nb.text_frame.paragraphs[0]; pp.alignment = PP_ALIGN.RIGHT
        self.run(pp, str(self.n), 10, color=GREY)
        s.notes_slide.notes_text_frame.text = notes
        return s

    def title_slide(self, title, subtitle, lines, notes):
        self.n += 1
        s = self.prs.slides.add_slide(self.blank)
        bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, self.W, self.H); bg.fill.solid(); bg.fill.fore_color.rgb = NAVY; bg.line.fill.background()
        acc = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Cm(2), Cm(9.6), Cm(6), Cm(0.18)); acc.fill.solid(); acc.fill.fore_color.rgb = TEAL; acc.line.fill.background()
        tb = s.shapes.add_textbox(Cm(2), Cm(2.4), self.W - Cm(4), Cm(7)); tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.BOTTOM
        self.run(tf.paragraphs[0], title, 34, True, WHITE)
        p = tf.add_paragraph(); self.run(p, subtitle, 20, False, PALE)
        tb = s.shapes.add_textbox(Cm(2), Cm(10.3), self.W - Cm(4), Cm(6)); tf = tb.text_frame; tf.word_wrap = True
        for i, line in enumerate(lines):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); self.run(p, line, 17, i == 0, WHITE); p.space_after = Pt(6)
        s.notes_slide.notes_text_frame.text = notes
        return s

    def picture(self, s, path, x, y, w=None, h=None):
        return s.shapes.add_picture(str(path), x, y, width=w, height=h)

    def callout(self, s, x, y, w, h, title, body, color=TEAL, size=15):
        box = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
        box.adjustments[0] = 0.08
        box.fill.solid(); box.fill.fore_color.rgb = LIGHT; box.line.color.rgb = color; box.line.width = Pt(1.5)
        tf = box.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.TOP
        tf.margin_left = tf.margin_right = Cm(0.4); tf.margin_top = Cm(0.25)
        self.run(tf.paragraphs[0], title, size + 2, True, color)
        tf.paragraphs[0].alignment = PP_ALIGN.LEFT
        for line in body:
            p = tf.add_paragraph(); self.rich(p, line, size, GREY); p.space_before = Pt(6); p.alignment = PP_ALIGN.LEFT
        return box

    def code(self, s, x, y, w, h, lines, size=14):
        box = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h); box.fill.solid(); box.fill.fore_color.rgb = LIGHT; box.line.fill.background()
        tf = box.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE; tf.margin_left = Cm(0.5)
        for i, line in enumerate(lines):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); self.run(p, line or " ", size, color=NAVY, font="Consolas")
            p.alignment = PP_ALIGN.LEFT
        return box

    def table(self, s, x, y, w, rows, col_w, size=13, row_h=Cm(0.9)):
        shp = s.shapes.add_table(len(rows), len(rows[0]), x, y, w, row_h * len(rows))
        t = shp.table
        for j, cw in enumerate(col_w):
            t.columns[j].width = cw
        for i, row in enumerate(rows):
            for j, val in enumerate(row):
                c = t.cell(i, j); c.text = ""
                p = c.text_frame.paragraphs[0]
                color = WHITE if i == 0 else GREY
                if i > 0 and val in ("Supported", "Not supported"):
                    color = TEAL if val == "Supported" else CORAL
                self.run(p, str(val), size, bold=(i == 0 or val in ("Supported", "Not supported")), color=color)
                c.margin_left = c.margin_right = Cm(0.15); c.margin_top = c.margin_bottom = Cm(0.05)
                c.fill.solid()
                c.fill.fore_color.rgb = NAVY if i == 0 else (LIGHT if i % 2 == 0 else WHITE)
        return t

    def save(self, path):
        self.prs.save(path)

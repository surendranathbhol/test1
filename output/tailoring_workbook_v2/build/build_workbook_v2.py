"""Builds learn_tailoring_india_english_v2.pdf from workbook_v2_content.md.

Usage:  python3 build_workbook_v2.py
The Markdown file is the single source of the text; figures.py and
worksheets.py supply the drawings and printable forms; style.py holds every
colour, font and size.
"""
import re
from pathlib import Path

from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Flowable, Frame,
                                KeepTogether, NextPageTemplate, PageBreak, PageTemplate,
                                Paragraph, Spacer, Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents

import figures
import style as S
import worksheets

HERE = Path(__file__).resolve().parent
OUT_DIR = HERE.parent
SOURCE = OUT_DIR / "workbook_v2_content.md"
TARGET = OUT_DIR / "learn_tailoring_india_english_v2.pdf"


# ---------------------------------------------------------------------------
# Paragraph styles
# ---------------------------------------------------------------------------

def make_styles():
    lead = lambda size: size * S.LEADING  # noqa: E731
    base = ParagraphStyle("body", fontName=S.FONT, bulletFontName=S.FONT, fontSize=S.SIZE_BODY,
                          leading=lead(S.SIZE_BODY), textColor=S.INK, spaceAfter=5)
    st = {
        "body": base,
        "h3": ParagraphStyle("h3", parent=base, fontName=S.FONT_BOLD, fontSize=S.SIZE_H3,
                             leading=lead(S.SIZE_H3), textColor=S.NAVY, spaceBefore=10,
                             spaceAfter=5),
        "h4": ParagraphStyle("h4", parent=base, fontName=S.FONT_BOLD, fontSize=S.SIZE_H4,
                             leading=lead(S.SIZE_H4), textColor=S.ACCENT, spaceBefore=6,
                             spaceAfter=2),
        "bullet": ParagraphStyle("bullet", parent=base, leftIndent=14, bulletIndent=3,
                                 spaceAfter=2.5),
        "cell": ParagraphStyle("cell", parent=base, fontSize=S.SIZE_TABLE,
                               leading=lead(S.SIZE_TABLE), spaceAfter=0),
        "cell_head": ParagraphStyle("cell_head", parent=base, fontName=S.FONT_BOLD,
                                    fontSize=S.SIZE_TABLE, leading=lead(S.SIZE_TABLE),
                                    textColor=S.WHITE, spaceAfter=0),
        "box": ParagraphStyle("box", parent=base, fontSize=S.SIZE_BODY - 0.5,
                              leading=lead(S.SIZE_BODY - 0.5), spaceAfter=0),
        "ws_title": ParagraphStyle("ws_title", parent=base, fontName=S.FONT_TITLE, fontSize=17,
                                   leading=21, textColor=S.NAVY, spaceAfter=2),
        "ws_note": ParagraphStyle("ws_note", parent=base, fontSize=S.SIZE_SMALL,
                                  leading=lead(S.SIZE_SMALL), textColor=S.MUTED),
        "toc0": ParagraphStyle("toc0", parent=base, fontName=S.FONT_BOLD, fontSize=9.5,
                               textColor=S.ACCENT, spaceBefore=5, spaceAfter=1, leading=12),
        "toc1": ParagraphStyle("toc1", parent=base, fontSize=10, leftIndent=12, leading=13,
                               spaceAfter=0),
    }
    return st


# ---------------------------------------------------------------------------
# Inline markup
# ---------------------------------------------------------------------------

def inline(s):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", s)
    return s


# ---------------------------------------------------------------------------
# Special flowables
# ---------------------------------------------------------------------------

class ChapterOpener(Flowable):
    """Coloured band with the chapter number, title, part name and intro line."""

    def __init__(self, number, title, intro, part):
        super().__init__()
        self.number, self.title, self.intro, self.part = number, title, intro, part
        self.height = 30 * mm

    def wrap(self, aw, ah):
        return S.FRAME_W, self.height

    def draw(self):
        c = self.canv
        w, h = S.FRAME_W, self.height
        c.setFillColor(S.NAVY)
        c.roundRect(0, 0, w, h, 6, stroke=0, fill=1)
        c.setFillColor(S.ACCENT)
        c.roundRect(0, 0, 26 * mm, h, 6, stroke=0, fill=1)
        c.rect(20 * mm, 0, 6 * mm, h, stroke=0, fill=1)
        c.setFillColor(S.WHITE)
        c.setFont(S.FONT_TITLE, 30)
        c.drawCentredString(13 * mm, h / 2 - 10, self.number)
        c.setFont(S.FONT_BOLD, 7.5)
        c.setFillColor(S.TAPE)
        c.drawString(31 * mm, h - 9 * mm, self.part.upper())
        c.setFillColor(S.WHITE)
        c.setFont(S.FONT_TITLE, S.SIZE_CHAPTER if len(self.title) < 34 else 18)
        c.drawString(31 * mm, h / 2 - 5, self.title)
        c.setFont(S.FONT_ITALIC, 9)
        c.setFillColor(S.SAND_DARK)
        c.drawString(31 * mm, 6 * mm, self.intro)


class Mark(Flowable):
    """Zero-size flowable that records the current chapter for headers and the TOC."""

    def __init__(self, kind, text, key):
        super().__init__()
        self.kind, self.text, self.key = kind, text, key

    def wrap(self, aw, ah):
        return 0, 0

    def draw(self):
        self.canv.bookmarkPage(self.key)
        self.canv.addOutlineEntry(self.text, self.key, level=0 if self.kind == "part" else 1)


def highlight_box(st, kind, body):
    label, bar, bg = S.BOX_STYLES[kind]
    p = Paragraph(f"<font name='{S.FONT_BOLD}' color='{bar.hexval()}'>{label}.</font> "
                  f"{inline(body)}", st["box"])
    t = Table([["", p]], colWidths=[3.5, S.FRAME_W - 3.5])
    t.setStyle(TableStyle([
        ("FONT", (0, 0), (-1, -1), S.FONT, S.SIZE_TABLE),
        ("BACKGROUND", (0, 0), (0, 0), bar), ("BACKGROUND", (1, 0), (1, 0), bg),
        ("LEFTPADDING", (1, 0), (1, 0), 9), ("RIGHTPADDING", (1, 0), (1, 0), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LEFTPADDING", (0, 0), (0, 0), 0), ("RIGHTPADDING", (0, 0), (0, 0), 0)]))
    return [Spacer(1, 3), t, Spacer(1, 6)]


def md_table(st, rows):
    header, body = rows[0], rows[1:]
    ncol = len(header)
    # column widths from content length, clamped
    weights, floors = [], []
    for i in range(ncol):
        col = [r[i] if i < len(r) else "" for r in rows]
        weights.append(min(max(max(len(x) for x in col), 4), 60) ** 0.8)
        words = [wd for x in col for wd in x.split()] or [""]
        floors.append(max(stringWidth(wd, S.FONT_BOLD, S.SIZE_TABLE) for wd in words) + 12)
    total = sum(weights)
    widths = [max(S.FRAME_W * wt / total, fl) for wt, fl in zip(weights, floors)]
    widths = [wd * S.FRAME_W / sum(widths) for wd in widths]
    data = [[Paragraph(inline(x), st["cell_head"]) for x in header]]
    for r in body:
        r = (r + [""] * ncol)[:ncol]
        data.append([Paragraph(inline(x), st["cell"]) for x in r])
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("FONT", (0, 0), (-1, -1), S.FONT, S.SIZE_TABLE),
        ("BACKGROUND", (0, 0), (-1, 0), S.NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [S.WHITE, S.SAND]),
        ("GRID", (0, 0), (-1, -1), 0.4, S.RULE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5)]))
    return [Spacer(1, 2), t, Spacer(1, 8)]


# ---------------------------------------------------------------------------
# Markdown parser (only the directives documented at the top of the content file)
# ---------------------------------------------------------------------------

def parse(md, st):
    meta, story = {}, []
    lines = re.sub(r"<!--.*?-->", "", md, flags=re.S).splitlines()
    part, ch_count, i, pending_part = "", 0, 0, None
    para = []

    def flush():
        if para:
            add(Paragraph(inline(" ".join(para)), st["body"]))
            para.clear()

    def add(*flowables):
        """Append; a preceding #### label is never left alone at the foot of a page."""
        if story and isinstance(story[-1], Paragraph) and story[-1].style.name == "h4":
            label = story.pop()
            story.extend([CondPageBreak(20 * mm), label])
        story.extend(flowables)

    while i < len(lines):
        raw = lines[i]
        ln = raw.strip()
        if not ln:
            flush()
            i += 1
            continue
        if ln.startswith("@meta"):
            k, v = ln[5:].split(":", 1)
            meta[k.strip()] = v.strip()
        elif ln == "::cover":
            story += [NextPageTemplate("body"), PageBreak()]
        elif ln == "::toc":
            flush()
            toc = TableOfContents()
            toc.levelStyles = [st["toc0"], st["toc1"]]
            toc.dotsMinLevel = 1
            story += [PageBreak(), Paragraph("Contents", st["ws_title"]), Spacer(1, 4 * mm),
                      toc]
        elif ln.startswith("# PART"):
            flush()
            part = ln[2:].replace(" | ", ": ")
            pending_part = Mark("part", part, f"part{len(story)}")
        elif ln.startswith("## "):
            flush()
            num, title, intro = [x.strip() for x in ln[3:].split("|")]
            ch_count += 1
            key = f"ch{num}"
            story.append(PageBreak())
            if pending_part:                      # part entry lands on its first chapter page
                story.append(pending_part)
                pending_part = None
            story += [Mark("chapter", f"{num}. {title}", key),
                      ChapterOpener(num, title, intro, part), Spacer(1, 6 * mm)]
            story[-2].toc_entry = (1, f"{num}.  {title}", key)
            story[-2].header = title
        elif ln.startswith("#### "):
            flush()
            story.append(Paragraph(inline(ln[5:]).upper(), st["h4"]))
        elif ln.startswith("### "):
            flush()
            story += [CondPageBreak(34 * mm), Paragraph(inline(ln[4:]), st["h3"])]
        elif ln.startswith("> "):
            flush()
            kind, body = ln[2:].split(":", 1)
            add(*highlight_box(st, kind.strip(), body.strip()))
        elif ln.startswith("[fig:"):
            flush()
            group = [figures.make_figure(ln[5:-1]), Spacer(1, 6)]
            while story and isinstance(story[-1], Paragraph) and \
                    story[-1].style.name in ("h3", "h4"):
                group.insert(0, story.pop())
            if story and isinstance(story[-1], CondPageBreak):
                story.pop()
            story.append(KeepTogether(group))
        elif ln.startswith("[ws:"):
            flush()
            story += worksheets.make_worksheet(ln[4:-1], st)
        elif ln == "[pagebreak]":
            flush()
            story.append(PageBreak())
        elif ln.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [x.strip() for x in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r"-+", x) for x in cells):
                    rows.append(cells)
                i += 1
            add(*md_table(st, rows))
            continue
        elif ln.startswith("- "):
            flush()
            add(Paragraph(inline(ln[2:]), st["bullet"], bulletText="•"))
        elif re.match(r"\d+\. ", ln):
            flush()
            n, rest = ln.split(". ", 1)
            add(Paragraph(inline(rest), st["bullet"], bulletText=f"{n}."))
        else:
            para.append(ln)
        i += 1
    flush()
    return meta, story


# ---------------------------------------------------------------------------
# Document
# ---------------------------------------------------------------------------

class WorkbookDoc(BaseDocTemplate):
    def __init__(self, path, meta):
        super().__init__(str(path), pagesize=(S.PAGE_W, S.PAGE_H),
                         leftMargin=S.MARGIN_X, rightMargin=S.MARGIN_X,
                         topMargin=S.MARGIN_TOP, bottomMargin=S.MARGIN_BOTTOM,
                         title=f"{meta.get('title')}: {meta.get('subtitle')}",
                         author=meta.get("author", ""), subject=meta.get("edition", ""),
                         creator="build_workbook_v2.py",
                         initialFontName=S.FONT)   # no unembedded Helvetica on any page
        self.meta = meta
        self.current = ""
        frame = Frame(S.MARGIN_X, S.MARGIN_BOTTOM, S.FRAME_W, S.FRAME_H, id="f",
                      leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([PageTemplate("cover", [frame], onPage=self.draw_cover),
                               PageTemplate("body", [frame], onPageEnd=self.draw_page)])

    def beforeDocument(self):
        self.current = ""

    def afterFlowable(self, f):
        entry = getattr(f, "toc_entry", None)
        if entry:
            self.notify("TOCEntry", (entry[0], entry[1], self.page, entry[2]))
            self.current = f.header
        if isinstance(f, Mark) and f.kind == "part":
            self.notify("TOCEntry", (0, f.text, self.page, f.key))

    def draw_page(self, c, doc):
        c.saveState()
        c.setFont(S.FONT_BOLD, 7.5)
        c.setFillColor(S.MUTED)
        y = S.PAGE_H - 12 * mm
        c.drawString(S.MARGIN_X, y, S.RUNNING_HEAD)
        c.drawRightString(S.PAGE_W - S.MARGIN_X, y, self.current.upper())
        c.setStrokeColor(S.RULE)
        c.setLineWidth(0.5)
        c.line(S.MARGIN_X, y - 3, S.PAGE_W - S.MARGIN_X, y - 3)
        c.line(S.MARGIN_X, 12 * mm, S.PAGE_W - S.MARGIN_X, 12 * mm)
        c.setFont(S.FONT, 8)
        c.drawCentredString(S.PAGE_W / 2, 7 * mm, str(doc.page))
        c.setFont(S.FONT, 6.5)
        c.drawRightString(S.PAGE_W - S.MARGIN_X, 7 * mm, S.PRINT_NOTE)
        c.restoreState()

    def draw_cover(self, c, doc):
        m = self.meta
        W, H = S.PAGE_W, S.PAGE_H
        c.saveState()
        c.setFillColor(S.SAND)
        c.rect(0, 0, W, H, stroke=0, fill=1)
        c.setFillColor(S.NAVY)
        c.rect(0, H * 0.52, W, H * 0.33, stroke=0, fill=1)
        c.setFillColor(S.ACCENT)
        c.rect(0, H * 0.52, W, 5, stroke=0, fill=1)
        x = 22 * mm
        c.setFillColor(S.TAPE)
        c.setFont(S.FONT_BOLD, 10)
        c.drawString(x, H * 0.80, "BEGINNER WORKBOOK · VERSION 2")
        c.setFillColor(S.WHITE)
        c.setFont(S.FONT_TITLE, 46)
        c.drawString(x, H * 0.71, m.get("title", ""))
        c.setFont(S.FONT, 12.5)
        sub = Paragraph(m.get("subtitle", ""), ParagraphStyle(
            "s", fontName=S.FONT, fontSize=13, leading=17, textColor=S.WHITE))
        sw, sh = sub.wrap(W * 0.62, 100)
        sub.drawOn(c, x, H * 0.66 - sh)
        c.setFont(S.FONT, 9)
        c.setFillColor(S.SAND_DARK)
        c.drawString(x, H * 0.55, m.get("edition", ""))
        items = ["Learn from zero: tools, machine, measuring, cloth and cutting",
                 "Step-by-step drawings for stitches, seams, piping, darts, zips and hooks",
                 "Six projects: bag, petticoat, pyjama, kurta, and the saree blouse",
                 "Blouse drafted by measurement, with a worked example",
                 "Trial, fitting and simple alterations",
                 "Printable worksheets, progress tracker and tailor's order book"]
        y = H * 0.45
        for it in items:
            c.setFillColor(S.ACCENT)
            c.rect(x, y + 1.5, 5, 5, stroke=0, fill=1)
            c.setFillColor(S.INK)
            c.setFont(S.FONT, 10.5)
            c.drawString(x + 12, y, it)
            y -= 17
        # tape along the bottom
        ty = 24 * mm
        c.setFillColor(S.TAPE)
        c.rect(0, ty, W, 13 * mm, stroke=0, fill=1)
        inch = 72
        c.setStrokeColor(S.INK)
        for k in range(int(W / (inch / 8)) + 1):
            xx = k * inch / 8
            ln = 6 * mm if k % 8 == 0 else 4 * mm if k % 4 == 0 else 2.5 * mm
            c.setLineWidth(0.6)
            c.line(xx, ty + 13 * mm, xx, ty + 13 * mm - ln)
            if k % 8 == 0 and k:
                c.setFont(S.FONT_BOLD, 7)
                c.setFillColor(S.INK)
                c.drawCentredString(xx, ty + 2 * mm, str(k // 8))
        c.setFont(S.FONT, 8)
        c.setFillColor(S.MUTED)
        c.drawString(x, 12 * mm, f"{m.get('author', '')}  ·  Printable A4 · Simple English")
        c.restoreState()


def build():
    S.register_fonts()
    st = make_styles()
    md = SOURCE.read_text(encoding="utf-8")
    # {key} placeholders in the text are filled from the @meta lines
    for key, value in re.findall(r"^@meta (\w+): (.*)$", md, flags=re.M):
        md = md.replace("{" + key + "}", value)
    meta, story = parse(md, st)
    doc = WorkbookDoc(TARGET, meta)
    doc.multiBuild(story)
    print(f"Wrote {TARGET} ({doc.page} pages)")


if __name__ == "__main__":
    build()

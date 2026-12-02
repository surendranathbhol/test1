"""Original instructional diagrams, drawn as vectors with ReportLab.

Every diagram matches the steps and numbers in workbook_v2_content.md.
The drafting diagrams are plotted from the same example numbers as the
tables in the text (one drawing unit = one inch), so text and drawing agree.
"""
import math
from contextlib import contextmanager

from reportlab.platypus import Flowable

import style as S

# ---------------------------------------------------------------------------
# Flowable wrapper and drawing helpers
# ---------------------------------------------------------------------------


class Figure(Flowable):
    """A full-width diagram with a sand background and an optional caption."""

    def __init__(self, draw_fn, height, caption=""):
        super().__init__()
        self.draw_fn = draw_fn
        self.fig_h = height
        self.caption = caption
        self.width = S.FRAME_W
        self.height = height + (14 if caption else 0) + 8

    def wrap(self, aw, ah):
        return self.width, self.height

    def draw(self):
        c = self.canv
        base = 14 if self.caption else 0
        c.saveState()
        c.translate(0, base + 4)
        draw_body(c, self.draw_fn, self.width, self.fig_h)
        c.restoreState()
        if self.caption:
            c.setFont(S.FONT_ITALIC, 8)
            c.setFillColor(S.MUTED)
            c.drawCentredString(self.width / 2, 3, self.caption)


def draw_body(c, draw_fn, w, h):
    """Sand panel plus the diagram itself (shared by the PDF figure and SVG export)."""
    c.setFillColor(S.SAND)
    c.setStrokeColor(S.SAND_DARK)
    c.roundRect(0, 0, w, h, 6, stroke=1, fill=1)
    c.setFont(S.FONT, 7.5)
    c.setFillColor(S.INK)
    c.setStrokeColor(S.INK)
    draw_fn(c, w, h)


_captured_labels = None   # a list while capture_labels() is active, else None


@contextmanager
def capture_labels():
    """Record every label passed to text() instead of drawing it.

    Used by the translated editions: the drawing is exported without text and
    each label is re-placed, translated, at the recorded position.
    The English build never enters this context, so its output is unchanged.
    """
    global _captured_labels
    _captured_labels = []
    try:
        yield _captured_labels
    finally:
        _captured_labels = None


def text(c, x, y, s, size=7.5, color=None, bold=False, align="left"):
    if _captured_labels is not None:
        _captured_labels.append({"x": x, "y": y, "s": s, "size": size, "bold": bold,
                                 "align": align, "color": (color or S.INK).hexval(),
                                 "matrix": c._currentMatrix})
        return
    c.setFillColor(color or S.INK)
    c.setFont(S.FONT_BOLD if bold else S.FONT, size)
    {"left": c.drawString, "centre": c.drawCentredString,
     "right": c.drawRightString}[align](x, y, s)


def badge(c, x, y, label, r=6.5, fill=None):
    """Numbered circle used to key a drawing to a table."""
    c.setFillColor(fill or S.ACCENT)
    c.circle(x, y, r, stroke=0, fill=1)
    text(c, x, y - 2.6, str(label), size=7 if len(str(label)) < 3 else 6,
         color=S.WHITE, bold=True, align="centre")


def line(c, x1, y1, x2, y2, width=1.0, color=None, dash=None):
    c.setStrokeColor(color or S.INK)
    c.setLineWidth(width)
    c.setDash(*dash) if dash else c.setDash()
    c.line(x1, y1, x2, y2)
    c.setDash()


def arrow(c, x1, y1, x2, y2, color=None, width=0.9, head=4.5, both=False):
    color = color or S.INK
    line(c, x1, y1, x2, y2, width, color)
    ends = [(x1, y1, x2, y2)] + ([(x2, y2, x1, y1)] if both else [])
    c.setFillColor(color)
    for ax, ay, bx, by in ends:
        ang = math.atan2(by - ay, bx - ax)
        p = c.beginPath()
        p.moveTo(bx, by)
        p.lineTo(bx - head * math.cos(ang - 0.4), by - head * math.sin(ang - 0.4))
        p.lineTo(bx - head * math.cos(ang + 0.4), by - head * math.sin(ang + 0.4))
        p.close()
        c.drawPath(p, stroke=0, fill=1)


def poly(c, pts, close=True, fill=None, stroke=None, width=1.0, dash=None):
    p = c.beginPath()
    p.moveTo(*pts[0])
    for pt in pts[1:]:
        p.lineTo(*pt)
    if close:
        p.close()
    c.setLineWidth(width)
    c.setStrokeColor(stroke or S.INK)
    c.setDash(*dash) if dash else c.setDash()
    if fill is not None:
        c.setFillColor(fill)
    c.drawPath(p, stroke=1, fill=1 if fill is not None else 0)
    c.setDash()


def panel_title(c, x, y, s):
    text(c, x, y, s, size=8, color=S.NAVY, bold=True)


class Draft:
    """Maps draft coordinates in inches (x right, y DOWN from the top line)
    to canvas points, so formulas from the text can be plotted directly."""

    def __init__(self, c, ox, oy, scale):
        self.c, self.ox, self.oy, self.k = c, ox, oy, scale

    def p(self, x, y):
        return self.ox + x * self.k, self.oy - y * self.k

    def line(self, a, b, **kw):
        line(self.c, *self.p(*a), *self.p(*b), **kw)

    def poly(self, pts, **kw):
        poly(self.c, [self.p(*q) for q in pts], **kw)

    def curve(self, a, c1, c2, b, width=1.2, color=None, dash=None):
        cv = self.c
        cv.setStrokeColor(color or S.INK)
        cv.setLineWidth(width)
        cv.setDash(*dash) if dash else cv.setDash()
        cv.bezier(*self.p(*a), *self.p(*c1), *self.p(*c2), *self.p(*b))
        cv.setDash()

    def dot(self, pt, label="", dx=4, dy=3, size=7.5, color=None):
        x, y = self.p(*pt)
        self.c.setFillColor(color or S.ACCENT)
        self.c.circle(x, y, 1.8, stroke=0, fill=1)
        if label:
            text(self.c, x + dx, y + dy, label, size=size, color=color or S.ACCENT, bold=True)

    def label(self, pt, s, dx=0, dy=0, size=7, color=None, align="left", bold=False):
        x, y = self.p(*pt)
        text(self.c, x + dx, y + dy, s, size=size, color=color or S.MUTED, align=align, bold=bold)

    def fold(self, x, y1, y2, label="FOLD OF CLOTH"):
        self.line((x, y1), (x, y2), width=1.4, color=S.ACCENT, dash=(5, 3))
        cx, cy = self.p(x, (y1 + y2) / 2)
        c = self.c
        c.saveState()
        c.translate(cx - 4, cy)
        c.rotate(90)
        text(c, 0, 0, label, size=6.5, color=S.ACCENT, bold=True, align="centre")
        c.restoreState()


# ---------------------------------------------------------------------------
# Part 1 diagrams
# ---------------------------------------------------------------------------


def fig_tools(c, w, h):
    cols, rows = 5, 2
    cw, rh = w / cols, (h - 10) / rows

    def cell(i):
        col, row = i % cols, i // cols
        return col * cw, h - 10 - (row + 1) * rh

    def tape(x, y):
        c.setFillColor(S.TAPE)
        c.roundRect(x + 10, y + 34, cw - 20, 12, 2, stroke=1, fill=1)
        for k in range(13):
            tx = x + 12 + k * (cw - 24) / 12
            line(c, tx, y + 46, tx, y + (40 if k % 4 else 37), 0.5)

    def scissors(x, y):
        cx, cy = x + cw / 2, y + 40
        c.setLineWidth(1.2)
        c.circle(cx - 22, cy + 6, 6, stroke=1, fill=0)
        c.circle(cx - 22, cy - 6, 6, stroke=1, fill=0)
        poly(c, [(cx - 16, cy + 4), (cx + 28, cy - 2), (cx - 12, cy)], fill=S.SAND_DARK)
        poly(c, [(cx - 16, cy - 4), (cx + 28, cy + 2), (cx - 12, cy)], fill=S.SAND_DARK)

    def chalk(x, y):
        cx, cy = x + cw / 2, y + 40
        poly(c, [(cx - 18, cy - 10), (cx + 18, cy - 10), (cx + 10, cy + 12), (cx - 10, cy + 12)],
             fill=S.WHITE)

    def lscale(x, y):
        x0, y0 = x + cw / 2 - 22, y + 24
        poly(c, [(x0, y0), (x0 + 44, y0), (x0 + 44, y0 + 6), (x0 + 6, y0 + 6),
                 (x0 + 6, y0 + 34), (x0, y0 + 34)], fill=S.SAND_DARK)

    def curve_tool(x, y):
        cx, cy = x + cw / 2, y + 40
        c.setFillColor(S.SAND_DARK)
        p = c.beginPath()
        p.moveTo(cx - 26, cy - 14)
        p.curveTo(cx - 10, cy + 20, cx + 10, cy + 16, cx + 26, cy + 14)
        p.lineTo(cx + 26, cy + 6)
        p.curveTo(cx + 8, cy + 6, cx - 8, cy + 6, cx - 18, cy - 14)
        p.close()
        c.setStrokeColor(S.INK)
        c.drawPath(p, stroke=1, fill=1)

    def pins(x, y):
        cx, cy = x + cw / 2, y + 38
        c.setFillColor(S.ACCENT)
        c.circle(cx, cy, 11, stroke=1, fill=1)
        for dx, dy in [(-6, 8), (0, 11), (6, 8)]:
            line(c, cx + dx, cy + dy, cx + dx * 1.6, cy + dy + 10, 0.8)
            c.setFillColor(S.NAVY)
            c.circle(cx + dx * 1.6, cy + dy + 10, 1.6, stroke=0, fill=1)

    def ripper(x, y):
        cx, cy = x + cw / 2, y + 40
        c.setFillColor(S.NAVY)
        c.roundRect(cx - 26, cy - 4, 26, 8, 3, stroke=0, fill=1)
        line(c, cx, cy, cx + 18, cy, 1.4)
        line(c, cx + 18, cy, cx + 24, cy + 5, 1.2)
        line(c, cx + 18, cy, cx + 22, cy - 4, 1.2)

    def needles(x, y):
        cx, cy = x + cw / 2, y + 40
        for dx in (-10, 0, 10):
            line(c, cx + dx, cy - 16, cx + dx, cy + 14, 1.1)
            c.ellipse(cx + dx - 1.2, cy + 8, cx + dx + 1.2, cy + 13)

    def wheel(x, y):
        cx, cy = x + cw / 2, y + 44
        c.setFillColor(S.SAND_DARK)
        c.circle(cx, cy, 9, stroke=1, fill=1)
        for k in range(12):
            a = k * math.pi / 6
            line(c, cx + 9 * math.cos(a), cy + 9 * math.sin(a),
                 cx + 12 * math.cos(a), cy + 12 * math.sin(a), 0.8)
        line(c, cx, cy - 9, cx, cy - 26, 2.2, S.NAVY)

    def thimble(x, y):
        cx, cy = x + cw / 2, y + 40
        poly(c, [(cx - 10, cy - 12), (cx + 10, cy - 12), (cx + 8, cy + 8), (cx - 8, cy + 8)],
             fill=S.SAND_DARK)
        c.setFillColor(S.SAND_DARK)
        c.ellipse(cx - 8, cy + 4, cx + 8, cy + 13, stroke=1, fill=1)

    items = [(tape, "Inch tape"), (scissors, "Tailor's scissors"), (chalk, "Tailor's chalk"),
             (lscale, "L-scale (square)"), (curve_tool, "French / hip curve"),
             (pins, "Pins and cushion"), (ripper, "Seam ripper"), (needles, "Hand needles"),
             (wheel, "Tracing wheel"), (thimble, "Thimble")]
    for i, (fn, label) in enumerate(items):
        x, y = cell(i)
        fn(x, y)
        text(c, x + cw / 2, y + 8, label, size=7.5, bold=True, align="centre")


def fig_machine(c, w, h):
    """Generic household straight-stitch machine, front view, with threading path."""
    ox, oy = w / 2 - 150, 22
    bed = (ox, oy, 300, 26)
    c.setFillColor(S.SAND_DARK)
    c.setStrokeColor(S.INK)
    c.setLineWidth(1.2)
    c.roundRect(*bed, 4, stroke=1, fill=1)
    c.roundRect(ox + 210, oy + 26, 52, 92, 6, stroke=1, fill=1)        # pillar
    c.roundRect(ox + 40, oy + 118, 222, 40, 10, stroke=1, fill=1)      # arm
    c.roundRect(ox + 40, oy + 72, 44, 86, 6, stroke=1, fill=1)         # head
    # needle bar, needle, presser foot
    nx = ox + 62
    line(c, nx, oy + 72, nx, oy + 44, 2.2)
    line(c, nx, oy + 44, nx, oy + 30, 0.9)
    poly(c, [(nx - 14, oy + 26), (nx + 12, oy + 26), (nx + 12, oy + 31), (nx - 10, oy + 31)],
         fill=S.NAVY)
    line(c, ox + 76, oy + 72, ox + 76, oy + 36, 1.6)                   # presser bar
    # feed dog
    for k in range(4):
        poly(c, [(nx - 10 + k * 6, oy + 22), (nx - 7 + k * 6, oy + 25), (nx - 4 + k * 6, oy + 22)],
             fill=S.INK)
    # bobbin (dashed, under plate)
    c.setDash(2, 2)
    c.circle(nx, oy + 12, 7, stroke=1, fill=0)
    c.setDash()
    # hand wheel
    c.setFillColor(S.SAND)
    c.circle(ox + 278, oy + 132, 22, stroke=1, fill=1)
    c.circle(ox + 278, oy + 132, 6, stroke=1, fill=0)
    # spool pin and reel
    sx = ox + 170
    line(c, sx, oy + 158, sx, oy + 178, 1.4)
    c.setFillColor(S.ACCENT)
    c.rect(sx - 6, oy + 160, 12, 14, stroke=1, fill=1)
    # bobbin winder
    c.setFillColor(S.SAND)
    c.circle(ox + 236, oy + 164, 5, stroke=1, fill=1)
    line(c, ox + 236, oy + 158, ox + 236, oy + 170, 0.8)
    # thread guide, tension discs, take-up lever
    gx, gy = ox + 110, oy + 160
    c.circle(gx, gy, 2.5, stroke=1, fill=0)
    c.setFillColor(S.WHITE)
    c.circle(ox + 54, oy + 128, 7, stroke=1, fill=1)
    c.circle(ox + 54, oy + 128, 3, stroke=1, fill=0)
    poly(c, [(ox + 70, oy + 140), (ox + 80, oy + 140), (ox + 80, oy + 143), (ox + 70, oy + 143)],
         fill=S.INK)
    # stitch length regulator
    c.setFillColor(S.WHITE)
    c.circle(ox + 236, oy + 80, 8, stroke=1, fill=1)
    line(c, ox + 236, oy + 80, ox + 241, oy + 86, 1)
    # threading path
    path = [(sx, oy + 174), (gx, gy), (ox + 54, oy + 135), (ox + 54, oy + 121),
            (ox + 75, oy + 141), (nx + 3, oy + 110), (nx + 1, oy + 40)]
    poly(c, path, close=False, stroke=S.ACCENT, width=1.1, dash=(3, 2))
    # threading order (small accent dots on path)
    for i, (px, py) in enumerate([(sx, oy + 174), (gx, gy), (ox + 54, oy + 128),
                                  (ox + 75, oy + 141), (nx + 1, oy + 42)], start=1):
        c.setFillColor(S.ACCENT)
        c.circle(px, py, 2.2, stroke=0, fill=1)
    # part number badges with leader lines (match table numbers)
    tags = [(1, sx, oy + 176, sx + 26, oy + 186), (2, gx, gy, gx - 6, oy + 182),
            (3, ox + 47, oy + 128, ox + 14, oy + 138), (4, ox + 72, oy + 142, ox + 20, oy + 162),
            (5, nx, oy + 36, ox + 6, oy + 50), (6, nx - 8, oy + 28, ox - 14, oy + 32),
            (7, nx - 4, oy + 23, ox - 14, oy + 12), (8, nx + 6, oy + 10, ox + 112, oy + 4),
            (9, ox + 296, oy + 140, ox + 318, oy + 150), (10, ox + 244, oy + 80, ox + 290, oy + 84),
            (11, ox + 240, oy + 167, ox + 262, oy + 186)]
    for n, px, py, bx, by in tags:
        line(c, px, py, bx, by, 0.5, S.MUTED)
        badge(c, bx, by, n)
    text(c, 12, 8, "Dashed line = top thread path.", size=7, color=S.MUTED)


def fig_grain(c, w, h):
    x0, y0, cw, ch = 40, 22, w - 190, h - 44
    c.setFillColor(S.CLOTH_WRONG)
    c.rect(x0, y0, cw, ch, stroke=1, fill=1)
    for yy in (y0, y0 + ch):        # selvedges
        c.setFillColor(S.SAND_DARK)
        c.rect(x0, yy - 4, cw, 8, stroke=0, fill=1)
    text(c, x0 + 6, y0 + ch + 7, "KINARA (SELVEDGE)", size=7, bold=True, color=S.NAVY)
    text(c, x0 + 6, y0 - 13, "KINARA (SELVEDGE)", size=7, bold=True, color=S.NAVY)
    text(c, x0 + cw + 6, y0 + ch / 2, "cut edge", size=7, color=S.MUTED)
    arrow(c, x0 + 30, y0 + ch * 0.72, x0 + cw - 30, y0 + ch * 0.72, S.ACCENT, 1.4, both=True)
    text(c, x0 + cw / 2, y0 + ch * 0.72 + 6, "LENGTHWISE GRAIN (straight grain): strongest",
         size=7.5, bold=True, color=S.ACCENT, align="centre")
    arrow(c, x0 + 40, y0 + 10, x0 + 40, y0 + ch - 10, S.NAVY, 1.2, both=True)
    text(c, x0 + 46, y0 + 16, "CROSSWISE GRAIN", size=7, bold=True, color=S.NAVY)
    s = min(ch - 30, cw * 0.35)
    bx = x0 + cw * 0.55
    arrow(c, bx, y0 + 12, bx + s, y0 + 12 + s, S.MUTED, 1.2, both=True)
    text(c, bx + s * 0.5 + 8, y0 + 12 + s * 0.5 - 8, "BIAS (45°): stretches most",
         size=7, bold=True, color=S.MUTED)
    tx = x0 + cw + 50
    for i, s2 in enumerate(["Lay the length of", "pieces along the", "lengthwise grain.",
                            "Cut piping strips", "on the bias."]):
        text(c, tx, y0 + ch - 20 - i * 11, s2, size=7.5)


def fig_tape(c, w, h):
    x0, y0, inch = 30, 28, (w - 60) / 4
    c.setFillColor(S.TAPE)
    c.rect(x0, y0, inch * 4, 34, stroke=1, fill=1)
    for k in range(4 * 8 + 1):
        x = x0 + k * inch / 8
        ln = 18 if k % 8 == 0 else 13 if k % 4 == 0 else 10 if k % 2 == 0 else 7
        line(c, x, y0 + 34, x, y0 + 34 - ln, 0.7)
        if k % 8 == 0:
            text(c, x, y0 + 4, str(k // 8), size=9, bold=True, align="centre")
    for k, lab in [(1, "⅛"), (2, "¼"), (4, "½"), (6, "¾"), (8, "1 inch")]:
        x = x0 + k * inch / 8
        arrow(c, x, y0 + 56, x, y0 + 37, S.ACCENT, 0.7, head=3.5)
        text(c, x, y0 + 60, lab, size=8, bold=True, color=S.ACCENT, align="centre")
    x = x0 + inch * 2 + 6 * inch / 8
    arrow(c, x, y0 + 56, x, y0 + 37, S.NAVY, 0.9, head=3.5)
    text(c, x, y0 + 60, "2¾ (example)", size=8, bold=True, color=S.NAVY, align="centre")


def fig_body(c, w, h):
    """Front and back figures with measurement numbers matching Chapter 7."""

    def figure(cx, base):
        k = 1.0
        head_y = base + 300 * k
        c.setFillColor(S.WHITE)
        c.setStrokeColor(S.INK)
        c.setLineWidth(1)
        c.circle(cx, head_y, 13, stroke=1, fill=1)
        body = [(cx - 5, head_y - 13), (cx - 5, head_y - 20), (cx - 34, head_y - 28),
                (cx - 38, head_y - 40), (cx - 46, head_y - 110), (cx - 50, head_y - 150),
                (cx - 42, head_y - 152), (cx - 34, head_y - 112), (cx - 30, head_y - 70),
                (cx - 28, head_y - 100), (cx - 36, head_y - 140), (cx - 30, head_y - 200),
                (cx - 26, head_y - 260), (cx - 22, head_y - 292), (cx - 6, head_y - 292),
                (cx - 4, head_y - 160), (cx + 4, head_y - 160), (cx + 6, head_y - 292),
                (cx + 22, head_y - 292), (cx + 26, head_y - 260), (cx + 30, head_y - 200),
                (cx + 36, head_y - 140), (cx + 28, head_y - 100), (cx + 30, head_y - 70),
                (cx + 34, head_y - 112), (cx + 42, head_y - 152), (cx + 50, head_y - 150),
                (cx + 46, head_y - 110), (cx + 38, head_y - 40), (cx + 34, head_y - 28),
                (cx + 5, head_y - 20), (cx + 5, head_y - 13)]
        poly(c, body, fill=S.WHITE)
        return head_y

    def girth(cx, y, half, n, side=1, dx=0):
        c.setDash(2, 1.5)
        line(c, cx - half, y, cx + half, y, 0.9, S.ACCENT, dash=(2, 1.5))
        bx = cx + side * (half + 12) + dx
        badge(c, bx, y, n, r=6)

    fx, bxc, base = w * 0.27, w * 0.73, 14
    hy = figure(fx, base)
    text(c, fx, base + 320, "FRONT", size=8, bold=True, color=S.NAVY, align="centre")
    for n, dy, half in [(3, 42, 30), (4, 52, 31), (5, 64, 30), (6, 72, 30), (7, 100, 30)]:
        girth(fx, hy - dy, half, n, side=-1)
    for n, dy, half, xoff in [(16, 62, 7, 40), (17, 108, 6, 45), (18, 140, 6, 46)]:
        line(c, fx + xoff - half, hy - dy, fx + xoff + half, hy - dy, 0.9, S.ACCENT, dash=(2, 1.5))
        badge(c, fx + xoff + half + 10, hy - dy, n, r=6)
    for n, dy, half, xoff in [(23, 175, 13, 17), (24, 220, 9, 15), (25, 245, 9, 16),
                              (26, 285, 7, 14)]:
        line(c, fx + xoff - half, hy - dy, fx + xoff + half, hy - dy, 0.9, S.ACCENT, dash=(2, 1.5))
        badge(c, fx + xoff + half + 10, hy - dy, n, r=6)
    c.setStrokeColor(S.ACCENT)
    c.setDash(2, 1.5)
    c.ellipse(fx + 26, hy - 50, fx + 44, hy - 26)            # armhole
    c.setDash()
    badge(c, fx + 56, hy - 26, 14, r=6)
    # front lengths on the left half
    arrow(c, fx - 12, hy - 22, fx - 12, hy - 56, S.NAVY, 0.8, head=3, both=True)
    badge(c, fx - 12, hy - 4 - 54, 8, r=5.5, fill=S.NAVY)
    arrow(c, fx - 4, hy - 20, fx - 4, hy - 40, S.NAVY, 0.8, head=3, both=True)
    badge(c, fx - 4, hy - 13, 19, r=5.5, fill=S.NAVY)
    line(c, fx - 12, hy - 52, fx + 12, hy - 52, 0.8, S.NAVY)
    badge(c, fx, hy - 47, 9, r=5.5, fill=S.NAVY)
    arrow(c, fx + 14, hy - 22, fx + 14, hy - 74, S.NAVY, 0.8, head=3, both=True)
    badge(c, fx + 20, hy - 84, 10, r=5.5, fill=S.NAVY)
    arrow(c, fx + 22, hy - 22, fx + 22, hy - 66, S.MUTED, 0.6, head=3, both=True)
    badge(c, fx + 30, hy - 60, 12, r=5.5, fill=S.MUTED)
    arrow(c, fx - 22, hy - 22, fx - 22, hy - 150, S.MUTED, 0.6, head=3, both=True)
    badge(c, fx - 22, hy - 158, 13, r=5.5, fill=S.MUTED)
    # height
    arrow(c, fx - 78, base + 8, fx - 78, hy + 13, S.MUTED, 0.6, head=3, both=True)
    badge(c, fx - 78, base + 160, 1, r=6, fill=S.MUTED)

    hy2 = figure(bxc, base)
    text(c, bxc, base + 320, "BACK", size=8, bold=True, color=S.NAVY, align="centre")
    arrow(c, bxc - 34, hy2 - 28, bxc + 34, hy2 - 28, S.ACCENT, 0.9, head=3, both=True)
    badge(c, bxc + 44, hy2 - 22, 2, r=6)
    arrow(c, bxc, hy2 - 20, bxc, hy2 - 72, S.NAVY, 0.8, head=3, both=True)
    badge(c, bxc + 9, hy2 - 54, 11, r=5.5, fill=S.NAVY)
    arrow(c, bxc - 6, hy2 - 20, bxc - 6, hy2 - 42, S.NAVY, 0.8, head=3, both=True)
    badge(c, bxc - 15, hy2 - 38, 20, r=5.5, fill=S.NAVY)
    arrow(c, bxc + 36, hy2 - 30, bxc + 48, hy2 - 140, S.ACCENT, 0.8, head=3, both=True)
    badge(c, bxc + 58, hy2 - 90, 15, r=6)
    line(c, bxc - 30, hy2 - 72, bxc + 30, hy2 - 72, 0.8, S.ACCENT, dash=(2, 1.5))
    arrow(c, bxc - 60, hy2 - 72, bxc - 60, base + 8, S.MUTED, 0.6, head=3, both=True)
    badge(c, bxc - 60, hy2 - 180, 21, r=6, fill=S.MUTED)
    arrow(c, bxc + 66, hy2 - 72, bxc + 66, base + 16, S.ACCENT, 0.6, head=3, both=True)
    badge(c, bxc + 66, hy2 - 230, 22, r=6)
    line(c, bxc - 90, base + 8, bxc + 90, base + 8, 0.6, S.MUTED)
    text(c, bxc + 92, base + 6, "floor", size=6.5, color=S.MUTED)
    text(c, w - 10, 4, "Dashed = round measurement · Arrow = length", size=7,
         color=S.MUTED, align="right")


# ---------------------------------------------------------------------------
# Part 2-3 diagrams
# ---------------------------------------------------------------------------


def fig_margin(c, w, h):
    d = Draft(c, w / 2 - 90, h - 18, 9)
    outer = [(-1, -1), (14, -1), (14, 13), (-1, 13)]
    inner = [(0, 0), (13, 0), (13, 12), (0, 12)]
    d.poly(outer, fill=S.CLOTH_WRONG, width=1, dash=(4, 2))
    d.poly(inner, width=1.6, stroke=S.ACCENT)
    d.label((14, 6), "cutting line (cut here)", dx=8, size=8, color=S.INK)
    d.label((13, 3), "stitching line (stitch here)", dx=24, size=8, color=S.ACCENT, bold=True)
    arrow(c, *d.p(13, 3), *d.p(15.5, 3), S.ACCENT, 0.7, head=3)
    arrow(c, *d.p(13, 9), *d.p(14, 9), S.INK, 0.7, head=3, both=True)
    d.label((14, 9), "margin", dx=6, size=8, color=S.INK)
    d.label((6.5, 6), "garment piece", size=9, color=S.MUTED, align="centre")


def fig_pattern_marks(c, w, h):
    d = Draft(c, S.FRAME_W / 2 - 50, h - 10, 6.0)
    piece = [(0, 0), (6, 0), (9, 2), (11, 6), (11, 20), (0, 20)]
    d.poly(piece, fill=S.WHITE, width=1.4)
    d.fold(0, 0.5, 19.5, "PLACE ON FOLD")
    arrow(c, *d.p(5, 16), *d.p(5, 6), S.NAVY, 1.2, both=True)
    d.label((5.4, 11), "grainline", size=7.5, color=S.NAVY, bold=True)
    d.poly([(11, 12.6), (11.6, 13), (11, 13.4)], fill=S.INK)
    d.label((11.8, 12.6), "notch", size=7.5, color=S.INK)
    d.line((7, 20), (7.6, 15), color=S.ACCENT)
    d.line((8.2, 20), (7.6, 15), color=S.ACCENT)
    d.dot((7.6, 15), "dart point", dx=4, dy=-2)
    d.label((2.5, 3.5), "KURTA BACK", size=8, color=S.INK, bold=True)
    d.label((2.5, 5), "Cut 1 on fold", size=7.5, color=S.INK)
    d.label((2.5, 6.4), "Name · date", size=7.5, color=S.INK)


def fig_folds(c, w, h):
    pw = w / 4
    titles = ["Lengthwise fold", "Crosswise fold", "Double fold", "Single layer"]
    notes = [["Kinara on kinara.", "Most common."], ["Cut edges together.", "Not for nap/one-way."],
             ["Both kinaras to centre:", "two folds, two pieces."],
             ["Opened flat, right side", "up: checks, bias."]]
    for i in range(4):
        x0, y0, bw, bh = i * pw + 18, 44, pw - 36, h - 84
        c.setFillColor(S.CLOTH_WRONG)
        c.rect(x0, y0, bw, bh, stroke=1, fill=1)
        if i == 0:
            line(c, x0, y0 + bh, x0 + bw, y0 + bh, 2.4, S.ACCENT)
            text(c, x0, y0 + bh + 4, "fold", size=6.5, color=S.ACCENT)
            line(c, x0, y0, x0 + bw, y0, 2, S.SAND_DARK)
            text(c, x0, y0 - 9, "kinaras", size=6.5, color=S.MUTED)
        elif i == 1:
            line(c, x0, y0, x0, y0 + bh, 2.4, S.ACCENT)
            text(c, x0 + 3, y0 + bh + 4, "fold (left)", size=6.5, color=S.ACCENT)
        elif i == 2:
            line(c, x0, y0 + bh, x0 + bw, y0 + bh, 2.4, S.ACCENT)
            line(c, x0, y0, x0 + bw, y0, 2.4, S.ACCENT)
            line(c, x0, y0 + bh / 2, x0 + bw, y0 + bh / 2, 1.4, S.SAND_DARK, dash=(3, 2))
            text(c, x0, y0 + bh / 2 + 3, "kinaras meet", size=6.5, color=S.MUTED)
        else:
            c.setFillColor(S.CLOTH_RIGHT)
            c.rect(x0, y0, bw, bh, stroke=1, fill=1)
        text(c, x0 + bw / 2, 26, titles[i], size=8, bold=True, align="centre")
        for k, s in enumerate(notes[i]):
            text(c, x0 + bw / 2, 15 - k * 9 + 0, s, size=6.8, color=S.MUTED, align="centre")


# ---------------------------------------------------------------------------
# Part 4 diagrams
# ---------------------------------------------------------------------------


def fig_hand_stitches(c, w, h):
    cols, rows = 3, 2
    cw, rh = w / cols, h / rows
    names = ["Running stitch", "Tacking (kaccha)", "Back stitch",
             "Hemming (turpai)", "Overcast", "Buttonhole stitch"]

    def frame(i):
        col, row = i % cols, i // cols
        x0, y0 = col * cw + 12, h - (row + 1) * rh + 18
        panel_title(c, x0, y0 + rh - 34, names[i])
        c.setFillColor(S.CLOTH_WRONG)
        c.rect(x0, y0, cw - 24, rh - 48, stroke=0, fill=1)
        return x0, y0, cw - 24, rh - 48

    def needle(x1, y1, x2, y2):
        line(c, x1, y1, x2, y2, 1.6, S.NAVY)
        c.setFillColor(S.WHITE)
        c.ellipse(x2 - 2, y2 - 1.2, x2 + 2, y2 + 1.2, stroke=1, fill=1)

    # running
    x0, y0, bw, bh = frame(0)
    my = y0 + bh / 2
    for k in range(6):
        line(c, x0 + 8 + k * 14, my, x0 + 16 + k * 14, my, 1.6, S.ACCENT)
    needle(x0 + 92, my, x0 + bw - 8, my + 8)
    text(c, x0 + 4, y0 + 4, "2-3 small stitches on the needle.", size=6.5)
    # tacking
    x0, y0, bw, bh = frame(1)
    my = y0 + bh / 2
    for k in range(4):
        line(c, x0 + 8 + k * 34, my, x0 + 32 + k * 34, my, 1.6, S.ACCENT)
    text(c, x0 + 8, my + 6, "½ inch on top", size=6.5)
    text(c, x0 + 4, y0 + 4, "Long on top, short under.", size=6.5)
    # back stitch with A B C
    x0, y0, bw, bh = frame(2)
    my = y0 + bh / 2
    for k in range(4):
        line(c, x0 + 10 + k * 18, my, x0 + 27 + k * 18, my, 1.6, S.ACCENT)
    ax, bx, cx = x0 + 82, x0 + 82 - 9, x0 + 82 + 18
    for lab, xx in (("B", x0 + 82), ("A", x0 + 100), ("C", x0 + 118)):
        c.setFillColor(S.NAVY)
        c.circle(xx, my, 1.8, stroke=0, fill=1)
        text(c, xx, my + 6, lab, size=7, bold=True, color=S.NAVY, align="centre")
    arrow(c, x0 + 100, my - 4, x0 + 84, my - 4, S.NAVY, 0.7, head=3)
    arrow(c, x0 + 84, my - 9, x0 + 117, my - 9, S.MUTED, 0.7, head=3)
    text(c, x0 + 4, y0 + 4, "Up at A, back down at B, up at C.", size=6.5)
    # hemming
    x0, y0, bw, bh = frame(3)
    c.setFillColor(S.CLOTH_RIGHT)
    c.rect(x0, y0 + 4, bw, bh * 0.4, stroke=0, fill=1)
    text(c, x0 + 4, y0 + 8, "folded hem edge", size=6.5, color=S.WHITE)
    fy = y0 + 4 + bh * 0.4
    for k in range(7):
        line(c, x0 + 14 + k * 18, fy - 6, x0 + 22 + k * 18, fy + 6, 1.4, S.NAVY)
    text(c, x0 + 22 + 6 * 18 - 4, fy + 9, "A", size=7, bold=True, color=S.NAVY)
    text(c, x0 + 14 + 6 * 18 - 4, fy - 15, "B", size=7, bold=True, color=S.NAVY)
    arrow(c, x0 + bw - 8, fy + 20, x0 + bw - 50, fy + 20, S.MUTED, 0.7, head=3)
    text(c, x0 + bw - 98, fy + 24, "work right to left", size=6.5, color=S.MUTED)
    # overcast
    x0, y0, bw, bh = frame(4)
    ey = y0 + bh * 0.55
    c.setFillColor(S.SAND)
    c.rect(x0, ey, bw, bh * 0.45, stroke=0, fill=1)
    line(c, x0, ey, x0 + bw, ey, 1, S.MUTED)
    text(c, x0 + 4, ey + 4, "cut edge", size=6.5, color=S.MUTED)
    for k in range(7):
        xx = x0 + 14 + k * 18
        line(c, xx, ey - 10, xx + 9, ey + 3, 1.4, S.NAVY)
        line(c, xx + 9, ey + 3, xx + 14, ey - 10, 0.6, S.NAVY, dash=(1.5, 1.5))
    text(c, x0 + 4, y0 + 4, "Thread goes over the edge.", size=6.5)
    # buttonhole
    x0, y0, bw, bh = frame(5)
    ey = y0 + bh * 0.62
    line(c, x0, ey, x0 + bw, ey, 1, S.MUTED)
    text(c, x0 + 4, ey + 4, "edge of the hole", size=6.5, color=S.MUTED)
    for k in range(10):
        xx = x0 + 12 + k * 9
        line(c, xx, ey, xx, ey - 16, 1.3, S.NAVY)
    line(c, x0 + 12, ey + 0.8, x0 + 12 + 9 * 9, ey + 0.8, 2, S.ACCENT)
    text(c, x0 + 12 + 10 * 9, ey - 20, "A", size=7, bold=True, color=S.NAVY)
    text(c, x0 + 12 + 10 * 9, ey + 3, "B", size=7, bold=True, color=S.NAVY)
    text(c, x0 + 4, y0 + 4, "Thread loops under the needle tip.", size=6.3)


def _layer(c, x1, x2, y, right_on_top, t=5):
    """Cross-section of one cloth layer: coloured strip = right side."""
    c.setFillColor(S.CLOTH_WRONG)
    c.rect(x1, y, x2 - x1, t, stroke=0, fill=1)
    c.setFillColor(S.CLOTH_RIGHT)
    c.rect(x1, y + (t - 1.6 if right_on_top else 0), x2 - x1, 1.6, stroke=0, fill=1)


def fig_seams(c, w, h):
    pw = w / 4
    titles = ["Plain seam: stitched", "Plain seam: pressed open", "French seam", "Double-stitched"]
    for i, t in enumerate(titles):
        panel_title(c, i * pw + 12, h - 18, t)
    my = h / 2 - 6
    # plain stitched: two layers right sides together, stitch line vertical near edge
    x0 = 18
    _layer(c, x0, x0 + 90, my + 2, right_on_top=False)
    _layer(c, x0, x0 + 90, my - 6, right_on_top=True)
    line(c, x0 + 76, my - 12, x0 + 76, my + 12, 1.4, S.NAVY, dash=(2, 1.5))
    text(c, x0 + 60, my - 24, "stitch", size=6.5, color=S.NAVY)
    text(c, x0, my - 40, "Right sides together.", size=6.8)
    # pressed open: T shape
    x0 = pw + 14
    _layer(c, x0, x0 + 50, my, right_on_top=True)
    _layer(c, x0 + 56, x0 + 106, my, right_on_top=True)
    _layer(c, x0 + 46, x0 + 50, my - 14, right_on_top=False, t=14)
    _layer(c, x0 + 56, x0 + 60, my - 14, right_on_top=False, t=14)
    poly(c, [(x0 + 50, my - 14), (x0 + 50, my), (x0 + 56, my), (x0 + 56, my - 14)], close=False,
         stroke=S.MUTED, width=0.6)
    text(c, x0, my - 40, "Margins pressed apart.", size=6.8)
    # french seam: 2 mini steps
    x0 = 2 * pw + 12
    _layer(c, x0, x0 + 40, my + 10, right_on_top=True)
    _layer(c, x0, x0 + 40, my + 4, right_on_top=False)
    line(c, x0 + 34, my, x0 + 34, my + 18, 1.2, S.NAVY, dash=(2, 1.5))
    text(c, x0 + 44, my + 8, "1  wrong sides together, ¼\"", size=6.3)
    _layer(c, x0, x0 + 46, my - 18, right_on_top=False)
    _layer(c, x0, x0 + 46, my - 24, right_on_top=True)
    c.setFillColor(S.SAND_DARK)
    c.roundRect(x0 + 40, my - 22, 10, 6, 2, stroke=1, fill=1)
    line(c, x0 + 36, my - 30, x0 + 36, my - 10, 1.2, S.NAVY, dash=(2, 1.5))
    text(c, x0 + 52, my - 22, "2  trim, turn, stitch ¼\"", size=6.3)
    text(c, x0, my - 40, "Raw edges hidden inside.", size=6.8)
    # double stitched
    x0 = 3 * pw + 12
    _layer(c, x0, x0 + 56, my, right_on_top=True)
    _layer(c, x0 + 52, x0 + 108, my + 4, right_on_top=True)
    _layer(c, x0 + 40, x0 + 56, my - 5, right_on_top=False)
    line(c, x0 + 56, my - 10, x0 + 56, my + 14, 1.2, S.NAVY, dash=(2, 1.5))
    line(c, x0 + 46, my - 10, x0 + 46, my + 14, 1.2, S.ACCENT, dash=(2, 1.5))
    text(c, x0, my - 40, "Margins to one side, 2nd line", size=6.8)
    text(c, x0, my - 49, "¼\" away through all layers.", size=6.8)
    # legend
    c.setFillColor(S.CLOTH_RIGHT)
    c.rect(14, 10, 14, 4, stroke=0, fill=1)
    text(c, 32, 9, "= right side of cloth (cross-section view)", size=6.8, color=S.MUTED)


def fig_curves(c, w, h):
    pw = w / 3
    titles = ["Inward curve: clips", "Outward curve: V-notches", "Corner: trim across"]
    for i, t in enumerate(titles):
        panel_title(c, i * pw + 14, h - 18, t)
    # inward: concave arc
    cx, cy, r = pw / 2, 10, 62
    c.setFillColor(S.CLOTH_WRONG)
    p = c.beginPath()
    p.moveTo(cx - r, cy + 70)
    p.arcTo(cx - r, cy + 70 - r, cx + r, cy + 70 + r, 180, 180)
    p.lineTo(cx + r, cy)
    p.lineTo(cx - r, cy)
    p.close()
    c.drawPath(p, stroke=1, fill=1)
    c.setStrokeColor(S.NAVY)
    c.setDash(2, 1.5)
    c.arc(cx - r + 8, cy + 70 - r + 8, cx + r - 8, cy + 70 + r - 8, 180, 180)
    c.setDash()
    for a in range(200, 345, 18):
        ang = math.radians(a)
        line(c, cx + r * math.cos(ang), cy + 70 + r * math.sin(ang),
             cx + (r - 6) * math.cos(ang), cy + 70 + (r - 6) * math.sin(ang), 1.2, S.ACCENT)
    # outward: convex
    cx = pw + pw / 2
    c.setFillColor(S.CLOTH_WRONG)
    c.setStrokeColor(S.INK)
    c.wedge(cx - 62, cy - 52, cx + 62, cy + 72, 0, 180, stroke=1, fill=1)
    c.setStrokeColor(S.NAVY)
    c.setDash(2, 1.5)
    c.arc(cx - 55, cy - 45, cx + 55, cy + 65, 0, 180)
    c.setDash()
    for a in range(20, 170, 22):
        ang = math.radians(a)
        px, py = cx + 62 * math.cos(ang), cy + 10 + 62 * math.sin(ang)
        qx, qy = cx + 55 * math.cos(ang), cy + 10 + 55 * math.sin(ang)
        t = math.radians(a + 90)
        c.setFillColor(S.SAND)
        poly(c, [(px + 3.5 * math.cos(t), py + 3.5 * math.sin(t)), (qx, qy),
                 (px - 3.5 * math.cos(t), py - 3.5 * math.sin(t))], fill=S.SAND, stroke=S.ACCENT)
    # corner
    x0, y0 = 2 * pw + 30, 8
    poly(c, [(x0, y0), (x0 + 100, y0), (x0 + 100, y0 + 48), (x0 + 52, y0 + 100), (x0, y0 + 100)],
         fill=S.CLOTH_WRONG)
    poly(c, [(x0, y0 + 92), (x0 + 92, y0 + 92), (x0 + 92, y0)], close=False,
         stroke=S.NAVY, dash=(2, 1.5))
    poly(c, [(x0 + 100, y0 + 48), (x0 + 100, y0 + 100), (x0 + 52, y0 + 100)], close=False,
         stroke=S.ACCENT, dash=(1.5, 1.5))
    text(c, x0 + 104, y0 + 80, "cut this", size=6.5, color=S.ACCENT)
    text(c, x0 + 104, y0 + 72, "corner off", size=6.5, color=S.ACCENT)


def fig_dart(c, w, h):
    pw = w / 3
    titles = ["1  Mark legs and point", "2  Fold, stitch wide end to point", "3  Tie off, press"]
    for i, t in enumerate(titles):
        panel_title(c, i * pw + 14, h - 18, t)
    for i in range(3):
        x0, y0, bw, bh = i * pw + 18, 16, pw - 36, h - 44
        c.setFillColor(S.CLOTH_WRONG)
        c.rect(x0, y0, bw, bh, stroke=0, fill=1)
    x0, y0 = 18, 16
    mx = x0 + (pw - 36) / 2
    line(c, mx - 16, y0, mx, y0 + 90, 1.2, S.ACCENT)
    line(c, mx + 16, y0, mx, y0 + 90, 1.2, S.ACCENT)
    line(c, mx, y0, mx, y0 + 90, 0.6, S.MUTED, dash=(2, 2))
    c.setFillColor(S.ACCENT)
    c.circle(mx, y0 + 90, 2.2, stroke=0, fill=1)
    text(c, mx + 6, y0 + 92, "point", size=6.8, color=S.ACCENT)
    text(c, mx + 18, y0 + 4, "legs", size=6.8, color=S.ACCENT)
    x0 = pw + 18
    mx = x0 + (pw - 36) / 2
    line(c, mx, y0, mx, y0 + 96, 1.6, S.INK)
    text(c, mx + 4, y0 + 40, "fold", size=6.8, color=S.MUTED)
    line(c, mx - 16, y0, mx - 1, y0 + 88, 1.2, S.NAVY, dash=(2, 1.5))
    arrow(c, mx - 24, y0 + 8, mx - 10, y0 + 70, S.NAVY, 0.6, head=3)
    text(c, mx - 58, y0 + 46, "stitch", size=6.8, color=S.NAVY)
    text(c, mx + 4, y0 + 88, "last 3 stitches", size=6.5, color=S.NAVY)
    text(c, mx + 4, y0 + 80, "on the fold", size=6.5, color=S.NAVY)
    x0 = 2 * pw + 18
    mx = x0 + (pw - 36) / 2
    c.setFillColor(S.SAND_DARK)
    poly(c, [(mx, y0), (mx - 16, y0), (mx, y0 + 90)], fill=S.SAND_DARK)
    line(c, mx, y0 + 90, mx + 4, y0 + 104, 0.8)
    line(c, mx, y0 + 90, mx - 4, y0 + 104, 0.8)
    text(c, mx + 8, y0 + 100, "knot, no reverse", size=6.5)
    arrow(c, mx + 30, y0 + 30, mx + 6, y0 + 30, S.MUTED, 0.7, head=3)
    text(c, mx + 32, y0 + 27, "press towards", size=6.5, color=S.MUTED)
    text(c, mx + 32, y0 + 18, "the centre", size=6.5, color=S.MUTED)


def fig_piping(c, w, h):
    pw = w / 4
    titles = ["1  Strip on right side", "2  Stitch ¼ inch, clip", "3  Wrap to wrong side",
              "4  Stitch on the fold"]
    for i, t in enumerate(titles):
        panel_title(c, i * pw + 10, h - 18, t)
    my = h / 2 - 10
    for i in range(4):
        x0 = i * pw + 14
        _layer(c, x0, x0 + pw - 40, my, right_on_top=True)        # garment
        if i < 2:
            _layer(c, x0 + pw - 70, x0 + pw - 40, my + 5, right_on_top=False, t=3)
            if i == 1:
                line(c, x0 + pw - 50, my - 6, x0 + pw - 50, my + 14, 1.2, S.NAVY, dash=(2, 1.5))
        else:
            ex = x0 + pw - 40
            c.setFillColor(S.ACCENT)
            p = c.beginPath()
            p.moveTo(ex - 24, my + 5)
            p.lineTo(ex, my + 5)
            p.curveTo(ex + 8, my + 5, ex + 8, my - 4, ex, my - 4)
            p.lineTo(ex - 24, my - 4)
            p.lineTo(ex - 24, my - 2.5)
            p.lineTo(ex, my - 2.5)
            p.curveTo(ex + 6, my - 2.5, ex + 6, my + 3.5, ex, my + 3.5)
            p.lineTo(ex - 24, my + 3.5)
            p.close()
            c.drawPath(p, stroke=0, fill=1)
            if i == 3:
                line(c, ex - 22, my - 12, ex - 22, my + 12, 1.2, S.NAVY, dash=(2, 1.5))
    text(c, 14, 14, "Strip: 1¼ inch (3 cm) wide, cut on the bias. Do not stretch it while stitching.",
         size=7, color=S.MUTED)


def fig_hem(c, w, h):
    x0, my = 40, h / 2
    _layer(c, x0, x0 + 260, my, right_on_top=False)
    ex = x0 + 260
    c.setStrokeColor(S.INK)
    c.setFillColor(S.CLOTH_WRONG)
    p = c.beginPath()
    p.moveTo(ex, my + 4)
    p.curveTo(ex + 8, my + 4, ex + 8, my - 6, ex, my - 6)
    p.lineTo(ex - 60, my - 6)
    p.curveTo(ex - 66, my - 6, ex - 66, my - 12, ex - 60, my - 12)
    p.lineTo(ex - 52, my - 12)
    c.drawPath(p, stroke=1, fill=0)
    line(c, ex - 56, my - 20, ex - 56, my + 10, 1.2, S.NAVY, dash=(2, 1.5))
    arrow(c, ex - 60, my - 26, ex, my - 26, S.ACCENT, 0.7, head=3, both=True)
    text(c, ex - 30, my - 36, "hem depth, e.g. 1 inch", size=7, color=S.ACCENT, align="centre")
    text(c, ex - 120, my - 22, "¼ inch turned in", size=7, color=S.MUTED)
    text(c, ex - 60, my + 16, "stitch close to the inner fold", size=7, color=S.NAVY)
    text(c, x0, my + 10, "garment (wrong side up)", size=7, color=S.MUTED)
    text(c, ex + 10, my - 2, "folded edge", size=7, color=S.MUTED)


def fig_hooks(c, w, h):
    x0, y0, bw, bh = w / 2 - 140, 20, 280, h - 44
    c.setFillColor(S.CLOTH_WRONG)
    c.rect(x0, y0, bw / 2 + 20, bh, stroke=1, fill=1)          # left front (under flap)
    c.setFillColor(S.CLOTH_RIGHT)
    c.rect(x0 + bw / 2, y0, bw / 2, bh, stroke=1, fill=1)      # right front (upper flap)
    line(c, x0 + bw / 2, y0 - 6, x0 + bw / 2, y0 + bh + 6, 1, S.NAVY, dash=(4, 2))
    text(c, x0 + bw / 2, y0 + bh + 8, "centre-front lines meet", size=7, color=S.NAVY, align="centre")
    for k in range(4):
        yy = y0 + 16 + k * (bh - 30) / 3
        c.setStrokeColor(S.INK)
        c.setLineWidth(1.2)
        c.arc(x0 + bw / 2 + 2, yy - 3, x0 + bw / 2 + 10, yy + 3, 90, 180)
        line(c, x0 + bw / 2 + 6, yy + 3, x0 + bw / 2 + 16, yy + 3, 1.2)
        line(c, x0 + bw / 2 + 6, yy - 3, x0 + bw / 2 + 16, yy - 3, 1.2)
        c.setStrokeColor(S.NAVY)
        c.arc(x0 + bw / 2 - 14, yy - 4, x0 + bw / 2 - 2, yy + 4, 270, 180)
    text(c, x0 + 8, y0 + bh - 12, "LEFT FRONT (under flap): eyes", size=7, bold=True)
    text(c, x0 + bw / 2 + 24, y0 + bh - 26, "RIGHT FRONT", size=7,
         bold=True, color=S.WHITE)
    text(c, x0 + bw / 2 + 24, y0 + bh - 36, "(upper flap): hooks", size=7,
         bold=True, color=S.WHITE)
    text(c, x0 + bw / 2 + 24, y0 + 8, "hooks 1-1¼ inch apart", size=7, color=S.WHITE)


def fig_zip(c, w, h):
    pw = w / 2
    panel_title(c, 14, h - 18, "Wrong side: zip face down on the pressed-open seam")
    panel_title(c, pw + 14, h - 18, "Right side: stitch round with the zipper foot")
    for i in range(2):
        x0, y0, bw, bh = i * pw + 30, 16, pw - 60, h - 46
        c.setFillColor(S.CLOTH_WRONG if i == 0 else S.CLOTH_RIGHT)
        c.rect(x0, y0, bw, bh, stroke=1, fill=1)
        mx = x0 + bw / 2
        line(c, mx, y0, mx, y0 + bh, 1, S.INK)
        if i == 0:
            c.setFillColor(S.NAVY)
            c.rect(mx - 9, y0 + 20, 18, bh - 30, stroke=0, fill=1)
            for k in range(int((bh - 34) / 4)):
                line(c, mx - 2, y0 + 24 + k * 4, mx + 2, y0 + 24 + k * 4, 0.8, S.TAPE)
            text(c, mx + 14, y0 + bh / 2, "zip teeth on the seam line", size=6.8)
        else:
            poly(c, [(mx - 8, y0 + bh - 10), (mx - 8, y0 + 20), (mx + 8, y0 + 20),
                     (mx + 8, y0 + bh - 10)], close=False, stroke=S.WHITE, width=1.2,
                 dash=(2, 1.5))
            text(c, mx + 14, y0 + 22, "¼ inch from the seam,", size=6.8, color=S.WHITE)
            text(c, mx + 14, y0 + 13, "across the bottom", size=6.8, color=S.WHITE)
            text(c, mx - 10, y0 + bh + 2 - 12, "", size=6)


# ---------------------------------------------------------------------------
# Part 5: project drafts (plotted from the worked examples in the text)
# ---------------------------------------------------------------------------


def fig_bag(c, w, h):
    d = Draft(c, 40, h - 20, 4.4)
    d.poly([(0, 0), (34, 0), (34, 15), (0, 15)], fill=S.CLOTH_WRONG, width=1.2)
    d.line((17, 0), (17, 15), color=S.ACCENT, dash=(4, 2))
    d.label((17, 7.5), "fold here", dx=4, size=7, color=S.ACCENT)
    d.label((17, -1.2), "34 inches (86 cm)", size=7.5, color=S.INK, align="centre")
    d.label((-0.5, 7.5), "15\"", size=7.5, color=S.INK, align="right")
    d.label((2, 13), "BODY - cut 1", size=7.5, color=S.INK, bold=True)
    for k in range(2):
        d.poly([(38, k * 6), (56, k * 6), (56, k * 6 + 4), (38, k * 6 + 4)], fill=S.CLOTH_WRONG)
        d.label((39, k * 6 + 2.6), "HANDLE 18 x 4 inches", size=6.8, color=S.INK)
    for x in (4, 26):
        d.dot((x + (0 if x == 4 else 0), 0.2))
    d.label((4, 16.6), "handles 4\" from each side, under the top fold", size=7, color=S.MUTED)


def fig_petticoat(c, w, h):
    # one panel (example: top 6 5/8, bottom 12 5/8, length 40)
    top, bot, L = 20 / 3, 38 / 3, 40   # 6⅔ and 12⅔ inches (worked example)
    d = Draft(c, 30, h - 20, 3.9)
    off = (bot - top) / 2
    d.poly([(off, 0), (off + top, 0), (bot, L), (0, L)], fill=S.CLOTH_WRONG, width=1.2)
    arrow(c, *d.p(bot / 2, L - 4), *d.p(bot / 2, 4), S.NAVY, 0.8, both=True)
    d.label((off + top / 2, -1.4), "top 6⅔\"", size=7, color=S.INK, align="centre")
    d.label((bot / 2, L + 2.6), "bottom 12⅔\"", size=7, color=S.INK, align="centre")
    d.label((bot + 0.6, L / 2), "40\"", size=7, color=S.INK)
    d.line((0, 8), (bot, 8), color=S.ACCENT, dash=(2, 2), width=0.8)
    d.label((bot + 0.6, 8), "hip check line", size=6.5, color=S.ACCENT)
    d.label((0, L + 5.2), "ONE PANEL (cut 6)", size=7.5, color=S.INK, bold=True)
    # layout on 44-inch cloth: 2 groups of 3 nested panels + waistband
    k = 2.55
    lx = 150
    e = Draft(c, lx, h - 26, k)
    e.poly([(0, 0), (88, 0), (88, 44), (0, 44)], fill=S.WHITE, width=1)
    e.label((44, -1.6), "cloth length about 2¼ m (88 inches)", size=7, color=S.INK, align="centre")
    e.label((88.6, 22), "44\"", size=7, color=S.INK)
    for g in range(2):
        x0 = g * 41
        y = 1
        for n in range(3):
            up = n % 2 == 0
            yt, yb = (y, y + (bot if up else top)), None
            # panel lies along the length (x); width across (y)
            if up:
                pts = [(x0, y), (x0 + L, y + off), (x0 + L, y + off + top), (x0, y + bot)]
            else:
                pts = [(x0, y + off), (x0 + L, y), (x0 + L, y + bot), (x0, y + off + top)]
            e.poly(pts, fill=S.CLOTH_WRONG, width=0.8)
            y += bot - off + 0.3 if n < 2 else 0
    e.poly([(82.5, 2), (86.5, 2), (86.5, 2 + 35), (82.5, 2 + 35)], fill=S.ACCENT_LIGHT,
           width=0.8)
    e.label((84.5, 41), "band", size=6.5, color=S.INK, align="centre")
    arrow(c, *e.p(2, 47), *e.p(30, 47), S.NAVY, 0.8, both=True)
    e.label((32, 47.2), "grain: panel length along the kinara", size=6.5, color=S.NAVY)
    e.label((0, 51.5), "LAYOUT: panels turned head-to-tail to save cloth", size=7.5, color=S.INK,
            bold=True)


def fig_pyjama(c, w, h):
    d = Draft(c, 60, h - 14, 5.6)
    B, C = 2, 14
    pts_out = [(0, 0), (11, 0), (11, B)]
    d.poly([(0, 0), (11, 0), (11, B), (0, B)], fill=S.SAND_DARK, width=0.6, dash=(2, 2))
    body = [(0, B), (11, B)]
    d.c.setFillColor(S.CLOTH_WRONG)
    # outline: fold (x=0) to top, seat curve to D, inner leg to F, bottom, back to fold
    p = d.c.beginPath()
    p.moveTo(*d.p(0, 0))
    p.lineTo(*d.p(11, 0))
    p.lineTo(*d.p(11, B + 4))
    p.curveTo(*d.p(11, B + 9), *d.p(11.4, C - 1), *d.p(12.5, C))
    p.lineTo(*d.p(7, 40))
    p.lineTo(*d.p(7, 41))
    p.lineTo(*d.p(0, 41))
    p.close()
    d.c.setStrokeColor(S.INK)
    d.c.setLineWidth(1.2)
    d.c.drawPath(p, stroke=1, fill=1)
    d.fold(0, 1, 40)
    d.line((0, B), (11, B), color=S.NAVY, dash=(3, 2), width=0.8)
    d.line((0, C), (12.5, C), color=S.NAVY, dash=(3, 2), width=0.8)
    d.line((0, 40), (7, 40), color=S.NAVY, dash=(3, 2), width=0.8)
    for pt, lab, dx in [((11, 0), "A", 4), ((11, B), "B", 4), ((0, C), "C", 4),
                        ((12.5, C), "D", 4), ((7, 40), "F", 4), ((7, 41), "G", 4)]:
        d.dot(pt, lab, dx=dx)
    d.label((9.5, (C + 40) / 2), "E: inner leg", size=7, color=S.ACCENT, align="right")
    d.label((11.6, B + 6), "seat curve", size=7, color=S.INK)
    notes = ["A  2\" casing fold above B", "B  width = hip ÷ 4 + 2 = 11",
             "C  seat line 12\" below B", "D  width = hip ÷ 4 + 3½ = 12½",
             "F  bottom = bottom round ÷ 2 = 7", "G  1\" hem below F",
             "", "Example: hip 36, length 38,", "bottom round 14 (inches)",
             "", "ONE LEG, cloth folded. Cut 2."]
    for i, s in enumerate(notes):
        text(c, w - 200, h - 40 - i * 12, s, size=7.5, bold=(i == len(notes) - 1))


def fig_kurta(c, w, h):
    d = Draft(c, 40, h - 22, 6.0)
    A, Bx, By = 3, 7.25, 1
    Cx, Cy, Dx, Dy, Ex, Ey, Fx, L = 10, 8.5, 9, 15, 11.25, 23, 11.75, 40
    # outline (front, deeper neck)
    p = c.beginPath()
    p.moveTo(*d.p(0, 7))
    p.curveTo(*d.p(2, 7), *d.p(A, 4), *d.p(A, 0))
    p.lineTo(*d.p(Bx, By))
    # armhole: curve passing 1 inch inside the straight line at its middle
    midx, midy = (Bx + Cx) / 2 - 1, (By + Cy) / 2
    p.curveTo(*d.p(midx, midy - 1), *d.p(midx, midy + 2.5), *d.p(Cx, Cy))
    p.lineTo(*d.p(Dx, Dy))
    p.lineTo(*d.p(Ex, Ey))
    p.lineTo(*d.p(Fx, L))
    p.lineTo(*d.p(0, L))
    p.close()
    c.setFillColor(S.CLOTH_WRONG)
    c.setStrokeColor(S.INK)
    c.setLineWidth(1.2)
    c.drawPath(p, stroke=1, fill=1)
    d.curve((0, 1), (1.5, 1), (A, 0.5), (A, 0), width=1, color=S.NAVY, dash=(3, 2))
    d.fold(0, 0.5, L - 0.5)
    for y, lab in [(Cy, "chest"), (Dy, "waist"), (Ey, "hip / slit")]:
        d.line((0, y), (12, y), color=S.NAVY, dash=(3, 2), width=0.6)
        d.label((12.2, y), lab, dy=-2, size=6.5, color=S.NAVY)
    for pt, lab in [((A, 0), "A"), ((Bx, By), "B"), ((Cx, Cy), "C"), ((Dx, Dy), "D"),
                    ((Ex, Ey), "E"), ((Fx, L), "F")]:
        d.dot(pt, lab)
    d.label((1, 6), "front neck 7", size=6.5, color=S.INK)
    d.label((3.4, 1.6), "back neck 1 (dotted)", size=6.5, color=S.NAVY)
    d.label((1, L - 2), "BODY: cut 1 front, 1 back", size=7, color=S.INK, bold=True)
    # sleeve
    s = Draft(c, w - 190, h - 34, 6.0)
    G, cap, H, SL = 7.5, 3.5, 5.5, 17
    p = c.beginPath()
    p.moveTo(*s.p(0, 0))
    p.curveTo(*s.p(3.5, 0), *s.p(5.5, cap - 1.5), *s.p(G, cap))
    p.lineTo(*s.p(H, SL))
    p.lineTo(*s.p(0, SL))
    p.close()
    c.setFillColor(S.CLOTH_WRONG)
    c.setStrokeColor(S.INK)
    c.drawPath(p, stroke=1, fill=1)
    s.fold(0, 0.5, SL - 0.5)
    s.dot((G, cap), "G")
    s.dot((H, SL), "H")
    s.line((0, cap), (G, cap), color=S.NAVY, dash=(3, 2), width=0.6)
    s.label((8, 1.6), "cap height 3½", size=6.5, color=S.NAVY)
    s.label((0.8, SL + 2.2), "SLEEVE: cut 2", size=7, color=S.INK, bold=True)
    s.label((0, -1.4), "Example: bust 36, waist 32, hip 40, shoulder 14½", size=6.8,
            color=S.MUTED)


def _blouse_body(c, d, is_front):
    """Draws the blouse body from the worked example in Chapter 20."""
    nk_w, nk_d, Bx, By = 3, 7, 7, 0.75
    Cx, Cy = (9.5, 8) if is_front else (9.25, 8)
    if is_front:
        side_w, cf_w = (9.25, 14.5), (0, 15.5)
    else:
        side_w, cf_w = (8.5, 14), (0, 14)
    p = c.beginPath()
    p.moveTo(*d.p(0, nk_d))
    p.curveTo(*d.p(2, nk_d), *d.p(nk_w, nk_d - 3), *d.p(nk_w, 0))
    p.lineTo(*d.p(Bx, By))
    midx, midy = (Bx + Cx) / 2 - 1, (By + Cy) / 2
    p.curveTo(*d.p(midx, midy - 1), *d.p(midx, midy + 2.4), *d.p(Cx, Cy))
    p.lineTo(*d.p(*side_w))
    p.curveTo(*d.p(6, side_w[1] + (0.6 if is_front else 0)),
              *d.p(3, cf_w[1]), *d.p(*cf_w))
    p.close()
    c.setFillColor(S.CLOTH_WRONG)
    c.setStrokeColor(S.INK)
    c.setLineWidth(1.2)
    c.drawPath(p, stroke=1, fill=1)
    d.line((0, Cy), (Cx + 1.5, Cy), color=S.NAVY, dash=(3, 2), width=0.6)
    d.label((Cx + 1.7, Cy), "chest line", dy=-2, size=6.5, color=S.NAVY)
    for pt, lab in [((Bx, By), "B"), ((Cx, Cy), "C"), (side_w, "D")]:
        d.dot(pt, lab)
    return Cx, Cy, side_w


def fig_blouse_front(c, w, h):
    d = Draft(c, 80, h - 22, 14)
    # hook extension 2 inches beyond CF
    d.poly([(-2, 7), (0, 7), (0, 15.5), (-2, 15.5)], fill=S.SAND_DARK, width=0.8)
    d.line((-1, 7), (-1, 15.5), color=S.ACCENT, dash=(3, 2), width=0.9)
    Cx, Cy, side_w = _blouse_body(c, d, True)
    d.line((0, -0.3), (0, 7), color=S.NAVY, width=0.6, dash=(2, 2))
    d.line((0, 7), (0, 15.8), color=S.NAVY, width=1.2)
    d.label((0, -0.9), "CF", size=7, color=S.NAVY, bold=True, align="centre")
    d.label((-1, 16.4), "fold", size=6.2, color=S.ACCENT, align="centre")
    d.label((0.3, 16.4), "← 2\" hook flap: fold back on the dashed line", size=6.5, color=S.INK)
    P = (3.5, 10)
    d.dot(P, "P", dx=-10, dy=3)
    # waist dart, 1 inch wide, point 1 inch below P
    d.poly([(3, 15.12), (3.5, 11), (4, 15.02)], close=False, stroke=S.ACCENT, width=1.1)
    # side dart: on side seam 2.5 below C, 1/2 wide, ending 1 inch before P
    sx0 = Cx + (side_w[0] - Cx) * (2.25 / (side_w[1] - Cy))
    sx1 = Cx + (side_w[0] - Cx) * (2.75 / (side_w[1] - Cy))
    vx, vy = sx0 - P[0], (Cy + 2.5) - P[1]
    n = math.hypot(vx, vy)
    tip = (P[0] + vx / n, P[1] + vy / n)
    d.poly([(sx0, Cy + 2.25), tip, (sx1, Cy + 2.75)], close=False, stroke=S.ACCENT, width=1.1)
    d.label((0.3, 3.4), "neck 3 wide, 7 deep", size=6.5, color=S.INK)
    d.label((5.6, 12.8), "waist dart 1\"", size=6.5, color=S.ACCENT)
    d.label((6.6, 9.6), "side dart ½\"", size=6.5, color=S.ACCENT)
    notes = ["Example: bust 36, under bust 30,", "shoulder 14, armhole 15,",
             "blouse length 15 (inches)", "", "B  shoulder 7 from CF, ¾ down",
             "C  8 down; 9½ wide", "P  bust point 10 down, 3½ in",
             "D  side waist 14½ down; CF 15½", "", "FRONT: cut 2 on double cloth"]
    for i, s in enumerate(notes):
        text(c, w - 170, h - 40 - i * 12, s, size=7.3, bold=(i == len(notes) - 1))


def fig_blouse_back(c, w, h):
    d = Draft(c, 80, h - 22, 14)
    _blouse_body(c, d, False)
    d.fold(0, 0.3, 13.7)
    d.poly([(3.875, 14), (4.25, 10), (4.625, 14)], close=False, stroke=S.ACCENT, width=1.1)
    d.label((4.8, 12.2), "back dart ¾\" x 4\"", size=6.5, color=S.ACCENT)
    d.label((0.6, 3.4), "neck 3 wide, 7 deep", size=6.5, color=S.INK)
    notes = ["B  shoulder 7 from CB, ¾ down", "C  8 down; 9¼ wide",
             "D  waist 14 down; 8½ wide", "", "BACK: cut 1 on fold"]
    for i, s in enumerate(notes):
        text(c, w - 170, h - 40 - i * 12, s, size=7.3, bold=(i == len(notes) - 1))


def fig_blouse_sleeve(c, w, h):
    d = Draft(c, 90, h - 22, 15)
    cap, half, bot, L = 4.25, 6.25, 6, 7
    p = c.beginPath()
    p.moveTo(*d.p(0, 0))
    p.curveTo(*d.p(3, 0), *d.p(4.6, cap - 1.6), *d.p(half, cap))
    p.lineTo(*d.p(bot, L))
    p.lineTo(*d.p(0, L))
    p.close()
    c.setFillColor(S.CLOTH_WRONG)
    c.setStrokeColor(S.INK)
    c.setLineWidth(1.2)
    c.drawPath(p, stroke=1, fill=1)
    d.fold(0, 0.3, L - 0.3)
    d.line((0, cap), (half, cap), color=S.NAVY, dash=(3, 2), width=0.6)
    d.dot((half, cap), "underarm", dx=4)
    d.dot((bot, L), "bottom", dx=4)
    arrow(c, *d.p(7.5, 0), *d.p(7.5, cap), S.NAVY, 0.7, head=3, both=True)
    d.label((7.8, cap / 2), "cap 4¼", size=6.8, color=S.NAVY)
    notes = ["Cap height = armhole ÷ 4 + ½ = 4¼", "Underarm width = (11 + 1½) ÷ 2 = 6¼",
             "Bottom width = (11 + 1) ÷ 2 = 6", "Length = 6 + 1 hem = 7", "",
             "SLEEVE: cut 2, centre on fold"]
    for i, s in enumerate(notes):
        text(c, w - 210, h - 40 - i * 12, s, size=7.3, bold=(i == len(notes) - 1))


def fig_wrinkles(c, w, h):
    pw = w / 4
    titles = ["Tight: lines across", "Too loose: folds down", "Too long: folds across",
              "Neck stands away"]
    for i, t in enumerate(titles):
        x0 = i * pw + pw / 2
        panel_title(c, i * pw + 10, h - 18, t)
        body = [(x0 - 28, h - 34), (x0 + 28, h - 34), (x0 + 34, 22), (x0 - 34, 22)]
        poly(c, body, fill=S.CLOTH_WRONG)
        c.setFillColor(S.SAND)
        c.ellipse(x0 - 10, h - 40, x0 + 10, h - 28, stroke=1, fill=1)
        for k in range(4):
            y = 40 + k * 16
            if i == 0:
                line(c, x0 - 24, y, x0 + 24, y + 2, 1, S.ACCENT)
            elif i == 1:
                line(c, x0 - 20 + k * 13, 28, x0 - 18 + k * 13, h - 50, 1, S.ACCENT)
            elif i == 2:
                c.setStrokeColor(S.ACCENT)
                c.setLineWidth(1)
                c.bezier(x0 - 26, y, x0 - 8, y + 5, x0 + 8, y - 5, x0 + 26, y)
        if i == 3:
            c.setStrokeColor(S.ACCENT)
            c.setLineWidth(1.4)
            c.arc(x0 - 14, h - 50, x0 + 14, h - 24, 200, 140)
            arrow(c, x0, h - 56, x0, h - 46, S.ACCENT, 0.8, head=3)


REGISTRY = {   # name -> (draw function, height in points, caption)
    "tools": (fig_tools, 150, "Must-have and buy-later tools"),
    "machine": (fig_machine, 215, "A common household machine. Numbers match the parts table"),
    "grain": (fig_grain, 150, "Grain directions on woven cloth"),
    "tape": (fig_tape, 100, "Each inch is divided into 8 parts"),
    "body": (fig_body, 345, "Measurement points. Numbers match the tables and the customer cards"),
    "margin": (fig_margin, 150, "Stitch on the inner line, cut on the outer line"),
    "pattern_marks": (fig_pattern_marks, 140, "Marks on a paper pattern piece"),
    "folds": (fig_folds, 150, "Four ways to fold the cloth (red line = fold)"),
    "hand_stitches": (fig_hand_stitches, 260, "Hand stitches with needle positions"),
    "seams": (fig_seams, 125, "Seams seen from the cut end (cross-section)"),
    "curves": (fig_curves, 135, "Dashed line = stitching. Cut up to ⅛ inch (3 mm) from it, never through it"),
    "dart": (fig_dart, 150, "Stitching a dart"),
    "piping": (fig_piping, 120, "Piping a neck edge (cross-section)"),
    "hem": (fig_hem, 100, "Double-fold hem (cross-section)"),
    "hooks": (fig_hooks, 150, "Front-opening blouse: hooks on the right front, eyes on the left"),
    "zip": (fig_zip, 170, "Centred zip"),
    "bag": (fig_bag, 110, "Cloth bag pieces"),
    "petticoat": (fig_petticoat, 215, "Petticoat panel and cutting layout (example numbers)"),
    "pyjama": (fig_pyjama, 255, "Pyjama leg draft (example numbers, inches)"),
    "kurta": (fig_kurta, 280, "Kurta body and sleeve draft (example numbers, inches)"),
    "blouse_front": (fig_blouse_front, 260, "Blouse front draft (example numbers, inches)"),
    "blouse_back": (fig_blouse_back, 230, "Blouse back draft (example numbers, inches)"),
    "blouse_sleeve": (fig_blouse_sleeve, 140, "Blouse sleeve draft (example numbers, inches)"),
    "wrinkles": (fig_wrinkles, 150, "Reading the lines at a trial"),
}


def make_figure(name):
    fn, height, caption = REGISTRY[name]
    return Figure(fn, height, caption)

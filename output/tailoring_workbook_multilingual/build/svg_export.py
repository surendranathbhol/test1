"""Exports the English edition's vector diagrams as SVG with translated labels.

The drawing code is reused unchanged from ../../tailoring_workbook_v2/build/figures.py.
Labels are captured (not drawn) through figures.capture_labels(), the label-free
drawing is converted to SVG with pdftocairo, and each label is added back as an
SVG <text> element, translated, at its recorded position and angle. The browser
then shapes Hindi / Odia text correctly.
"""
import html
import itertools
import math
import re
import subprocess
import tempfile
from pathlib import Path

from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas

import figures
import style as S

_svg_count = itertools.count(1)   # gives every inline SVG its own id prefix
MAX_GROWTH = 1.35       # a translated label may be this much wider than the English one
MIN_SCALE = 0.72        # ...before its font is reduced, but never below this factor


def css_color(color):
    """ReportLab Color or its hexval() string -> CSS '#rrggbb'."""
    value = color if isinstance(color, str) else color.hexval()
    return "#" + value[2:] if value.startswith("0x") else value


def _label_width(label):
    return stringWidth(label["s"], S.FONT_BOLD if label["bold"] else S.FONT, label["size"])


def _svg_text(label, translated, page_h, measure):
    a, b, _c, _d, e, f = label["matrix"]
    x = a * label["x"] + _c * label["y"] + e
    y = page_h - (b * label["x"] + _d * label["y"] + f)
    angle = -math.degrees(math.atan2(b, a))
    size = label["size"]
    en_w = _label_width(label)
    tr_w = measure(translated, size, label["bold"])
    if en_w > 15 and tr_w > en_w * MAX_GROWTH:
        size *= max(MIN_SCALE, en_w * MAX_GROWTH / tr_w)
    anchor = {"left": "start", "centre": "middle", "right": "end"}[label["align"]]
    rotate = f' transform="rotate({angle:.2f} {x:.2f} {y:.2f})"' if abs(angle) > 0.01 else ""
    weight = ' font-weight="bold"' if label["bold"] else ""
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size:.2f}" fill="{css_color(label["color"])}"'
            f' text-anchor="{anchor}"{weight}{rotate}>{html.escape(translated)}</text>')


def render(draw, width, height, translate, measure):
    """Return inline SVG markup for a drawing callback `draw(canvas)`.

    translate(text) -> translated text; measure(text, size, bold) -> width in points.
    """
    with tempfile.TemporaryDirectory() as tmp:
        pdf, svg = Path(tmp, "f.pdf"), Path(tmp, "f.svg")
        c = Canvas(str(pdf), pagesize=(width, height))
        with figures.capture_labels() as labels:
            draw(c)
        c.showPage()
        c.save()
        subprocess.run(["pdftocairo", "-svg", str(pdf), str(svg)], check=True)
        markup = svg.read_text(encoding="utf-8")
    markup = re.sub(r"<\?xml[^>]*>\s*", "", markup)
    # ids (clip paths, glyphs) must be unique across the whole HTML page,
    # otherwise url(#clip-0) in a later figure resolves to the first figure
    prefix = f"s{next(_svg_count)}-"
    markup = re.sub(r'id="([^"]+)"', rf'id="{prefix}\1"', markup)
    markup = re.sub(r'url\(#([^)]+)\)', rf'url(#{prefix}\1)', markup)
    markup = re.sub(r'href="#([^"]+)"', rf'href="#{prefix}\1"', markup)
    # scale to the column width (pdftocairo sizes the SVG in px, which is 75% of pt)
    markup = re.sub(r'<svg([^>]*?) width="[^"]*" height="[^"]*"( viewBox="[^"]*")?',
                    rf'<svg\1 width="100%" viewBox="0 0 {width:.2f} {height:.2f}"', markup, count=1)
    texts = "\n".join(_svg_text(lb, translate(lb["s"]), height, measure) for lb in labels)
    return markup.replace("</svg>", f'<g class="labels">{texts}</g></svg>')


def render_figure(name, translate, measure):
    fn, height, caption = figures.REGISTRY[name]
    svg = render(lambda c: figures.draw_body(c, fn, S.FRAME_W, height), S.FRAME_W, height,
                 translate, measure)
    return svg, caption


def render_flowable(flowable, translate, measure):
    """SVG for a custom-drawn worksheet flowable (drill sheet, croquis grid)."""
    w, h = flowable.wrap(S.FRAME_W, S.FRAME_H)

    def draw(c):
        flowable.canv = c
        flowable.draw()

    return render(draw, w, h, translate, measure)

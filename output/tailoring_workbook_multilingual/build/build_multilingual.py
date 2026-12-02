"""Builds the Hindi and Odia editions of the Learn Tailoring workbook.

Usage:  python3 build_multilingual.py hi|or [hi|or ...]

Inputs
  <lang>_translation_source.md   translated text in the same directive format as
                                 ../../tailoring_workbook_v2/workbook_v2_content.md,
                                 plus "@t English => translation" lines for every
                                 diagram label and worksheet string.
Reused unchanged from the English build (../../tailoring_workbook_v2/build)
  figures.py    all diagrams (labels re-placed in translation via svg_export.py)
  worksheets.py all printable forms (converted to HTML below)
  style.py      colours and page geometry
Process
  Markdown -> HTML -> Chromium PDF (shapes Devanagari / Odia correctly)
  pass 1 finds the page of every chapter, pass 2 writes those numbers into the
  contents page, then headers and page numbers are stamped onto every page.
"""
import html
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
EN_BUILD = HERE.parents[1] / "tailoring_workbook_v2" / "build"
sys.path.insert(0, str(EN_BUILD))

from pypdf import PdfReader, PdfWriter                       # noqa: E402
from reportlab.lib.units import mm                           # noqa: E402
from reportlab.pdfbase import pdfmetrics                     # noqa: E402
from reportlab.pdfbase.ttfonts import TTFont                 # noqa: E402
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table  # noqa: E402

import figures                                                # noqa: E402,F401
import style as S                                             # noqa: E402
import svg_export                                             # noqa: E402
from svg_export import css_color                              # noqa: E402
import worksheets                                             # noqa: E402
from build_workbook_v2 import make_styles                     # noqa: E402
from lang_config import LANGUAGES, LATIN_BOLD, LATIN_REGULAR  # noqa: E402

PRINT_JS = HERE / "print_pdf.js"
TOC_PLACEHOLDER = "00"
NUMERIC_ONLY = re.compile(r'[\d\s.,+=x÷/()"\'½¼¾⅛⅔⅓⅜⅝⅞☐-]*')


# ---------------------------------------------------------------------------
# Translation source
# ---------------------------------------------------------------------------

class Source:
    """Parsed translation file: meta values, cover items, label dictionary, body text."""

    def __init__(self, path):
        text = re.sub(r"<!--.*?-->", "", path.read_text(encoding="utf-8"), flags=re.S)
        self.meta, self.labels, self.cover_items, body = {}, {}, [], []
        for line in text.splitlines():
            if line.startswith("@meta "):
                key, value = line[6:].split(":", 1)
                self.meta[key.strip()] = value.strip()
            elif line.startswith("@cover "):
                self.cover_items.append(line[7:].strip())
            elif line.startswith("@t "):
                english, translated = line[3:].split(" => ", 1)
                self.labels[english.strip()] = translated.strip()
            else:
                body.append(line)
        self.body = "\n".join(body)
        for key, value in self.meta.items():
            self.body = self.body.replace("{" + key + "}", value)
        self.missing = []

    def t(self, english):
        """Translate a diagram or worksheet string; numbers and single letters pass through."""
        key = english.strip()
        if not key or NUMERIC_ONLY.fullmatch(key) or re.fullmatch(r"[A-Z]{1,2}", key):
            return english
        if key not in self.labels:
            if key not in self.missing:
                self.missing.append(key)
            return english
        return self.labels[key]


# ---------------------------------------------------------------------------
# Text helpers
# ---------------------------------------------------------------------------

def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", s)
    return s


def make_measure(lang):
    """Approximate label width (points), choosing the font per character."""
    cfg = LANGUAGES[lang]
    names = {}
    for kind, path in (("ind", cfg["font_regular"]), ("indb", cfg["font_bold"]),
                       ("lat", LATIN_REGULAR), ("latb", LATIN_BOLD)):
        names[kind] = f"ML-{lang}-{kind}"
        pdfmetrics.registerFont(TTFont(names[kind], str(path)))
    script = re.compile(f"[{cfg['script_range']}]")

    def measure(s, size, bold):
        return sum(pdfmetrics.stringWidth(
            ch, names["indb" if bold else "ind"] if script.match(ch)
            else names["latb" if bold else "lat"], size) for ch in s)
    return measure


# ---------------------------------------------------------------------------
# Worksheets: platypus flowables from worksheets.py -> HTML
# ---------------------------------------------------------------------------

def _cell_html(value, src):
    if isinstance(value, Paragraph):
        raw = value.text
        plain = re.sub(r"<[^>]+>", "", raw)
        out = inline(src.t(plain))
        if raw.startswith("<b>") and raw.endswith("</b>") and "<b>" not in out:
            out = f"<b>{out}</b>"
        return out
    return inline(src.t(str(value))) if value not in (None, "") else ""


def _table_html(t, src):
    lines = [c[0] for c in t._linecmds]
    header = any(c[0] == "BACKGROUND" and c[1] == (0, 0) and c[2] == (-1, 0)
                 for c in t._bkgrndcmds)
    zebra = any(c[0] == "ROWBACKGROUNDS" for c in t._bkgrndcmds)
    total = sum(t._colWidths)
    cols = "".join(f'<col style="width:{w / total * 100:.2f}%">' for w in t._colWidths)
    if "GRID" in lines:
        kind = "grid" + (" zebra" if zebra else "")
    elif "BOX" in lines:
        kind = "writebox"
    else:
        kind = "fields"
    rows = []
    for r, row in enumerate(t._cellvalues):
        h = t._rowHeights[r] if t._rowHeights else None
        style = f' style="height:{h:.1f}pt"' if h else ""
        tag = "th" if header and r == 0 else "td"
        cells = "".join(f"<{tag}>{_cell_html(v, src)}</{tag}>" for v in row)
        rows.append(f"<tr{style}>{cells}</tr>")
    return f'<table class="ws {kind}"><colgroup>{cols}</colgroup>{"".join(rows)}</table>'


def _flowable_html(f, src, measure):
    if isinstance(f, KeepTogether):
        return "".join(_flowable_html(x, src, measure) for x in f._content)
    if isinstance(f, Spacer):
        return f'<div style="height:{f.height:.1f}pt"></div>'
    if isinstance(f, Paragraph):
        cls = f.style.name
        tag = "h2" if cls == "ws_title" else "p"
        return f'<{tag} class="{cls}">{_cell_html(f, src)}</{tag}>'
    if isinstance(f, Table):
        return _table_html(f, src)
    return f'<div class="ws-drawing">{svg_export.render_flowable(f, src.t, measure)}</div>'


def worksheet_html(name, src, measure, styles):
    inner = "".join(_flowable_html(f, src, measure)
                    for f in worksheets.make_worksheet(name, styles))
    return f'<section class="worksheet">{inner}</section>'


# ---------------------------------------------------------------------------
# Markdown body -> HTML (same directives as the English content file)
# ---------------------------------------------------------------------------

def body_html(src, measure, styles, toc_pages):
    out, para, toc = [], [], []
    lines = src.body.splitlines()
    part, i = "", 0

    def flush():
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>")
            para.clear()

    while i < len(lines):
        ln = lines[i].strip()
        if not ln:
            flush()
        elif ln == "::cover":
            out.append(cover_html(src))
        elif ln == "::toc":
            flush()
            out.append("@@TOC@@")
        elif ln.startswith("# PART"):
            flush()
            number = re.search(r"\d+", ln).group()
            part = f'{src.meta["part_label"]} {number}: {ln.split("|", 1)[1].strip()}'
            toc.append(("part", number, part))
        elif ln.startswith("## "):
            flush()
            num, title, intro = [x.strip() for x in ln[3:].split("|")]
            toc.append(("chapter", num, title))
            out.append(f'<section class="chapter"><div class="opener">'
                       f'<span class="mk">@@CH{num}@@</span><div class="num">{num}</div>'
                       f'<div class="otext"><div class="part">{inline(part)}</div>'
                       f'<h1>{inline(title)}</h1><div class="intro">{inline(intro)}</div>'
                       f'</div></div>')
        elif ln.startswith("#### "):
            flush()
            out.append(f'<h4>{inline(ln[5:])}</h4>')
        elif ln.startswith("### "):
            flush()
            out.append(f'<h3>{inline(ln[4:])}</h3>')
        elif ln.startswith("> "):
            flush()
            kind, text = ln[2:].split(":", 1)
            kind = kind.strip()
            label = src.meta.get(f"box_{kind.lower()}", kind.title())
            out.append(f'<div class="box {kind.lower()}"><b>{inline(label)}.</b> '
                       f'{inline(text.strip())}</div>')
        elif ln.startswith("[fig:"):
            flush()
            svg, caption = svg_export.render_figure(ln[5:-1], src.t, measure)
            out.append(f'<figure>{svg}<figcaption>{inline(src.t(caption))}</figcaption></figure>')
        elif ln.startswith("[ws:"):
            flush()
            out.append(worksheet_html(ln[4:-1], src, measure, styles))
        elif ln == "[pagebreak]":
            flush()
            out.append('<div class="pb"></div>')
        elif ln.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [x.strip() for x in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r"-+", x) for x in cells):
                    rows.append(cells)
                i += 1
            head = "".join(f"<th>{inline(x)}</th>" for x in rows[0])
            body = "".join("<tr>" + "".join(f"<td>{inline(x)}</td>" for x in r) + "</tr>"
                           for r in rows[1:])
            out.append(f'<table class="md"><thead><tr>{head}</tr></thead>'
                       f'<tbody>{body}</tbody></table>')
            continue
        elif ln.startswith("- "):
            flush()
            out.append(f'<ul><li>{inline(ln[2:])}</li></ul>')
        elif re.match(r"\d+\. ", ln):
            flush()
            n, rest = ln.split(". ", 1)
            out.append(f'<ol start="{n}"><li>{inline(rest)}</li></ol>')
        else:
            para.append(ln)
        i += 1
    flush()
    doc = "\n".join(out)
    doc = re.sub(r"</ul>\s*<ul>", "", doc)
    doc = re.sub(r'</ol>\s*<ol start="\d+">', "", doc)
    return doc.replace("@@TOC@@", toc_html(src, toc, toc_pages)), toc


def toc_html(src, toc, pages):
    rows, chapter_pages = [], pages or {}
    for kind, num, title in toc:
        if kind == "part":
            nxt = next((n for k, n, _ in toc[toc.index((kind, num, title)) + 1:]
                        if k == "chapter"), None)
            page = chapter_pages.get(nxt, TOC_PLACEHOLDER)
            rows.append(f'<div class="toc0"><span>{inline(title)}</span>'
                        f'<span>{page}</span></div>')
        else:
            page = chapter_pages.get(num, TOC_PLACEHOLDER)
            rows.append(f'<div class="toc1"><span>{num}. {inline(title)}</span>'
                        f'<span class="dots"></span><span>{page}</span></div>')
    return (f'<section class="toc"><h2 class="ws_title">{inline(src.meta["contents"])}</h2>'
            + "".join(rows) + "</section>")


def tape_svg():
    ticks = []
    for k in range(0, 8 * 8 + 1):
        x = k * 9
        ln = 17 if k % 8 == 0 else 11 if k % 4 == 0 else 7
        ticks.append(f'<line x1="{x}" y1="0" x2="{x}" y2="{ln}" stroke="{css_color(S.INK)}" '
                     f'stroke-width="0.6"/>')
        if k % 8 == 0 and k:
            ticks.append(f'<text x="{x}" y="33" font-size="7" font-weight="bold" '
                         f'text-anchor="middle">{k // 8}</text>')
    return (f'<svg class="tape" viewBox="0 0 595 37" preserveAspectRatio="none">'
            f'{"".join(ticks)}</svg>')


def cover_html(src):
    m = src.meta
    items = "".join(f"<li>{inline(x)}</li>" for x in src.cover_items)
    return (f'<section class="cover"><div class="band"><div class="kicker">{inline(m["kicker"])}'
            f'</div><div class="title">{inline(m["title"])}</div>'
            f'<div class="subtitle">{inline(m["subtitle"])}</div>'
            f'<div class="edition">{inline(m["edition"])}</div></div>'
            f'<ul class="items">{items}</ul>{tape_svg()}'
            f'<div class="byline">{inline(m["author"])}</div></section>')


def fit_script():
    """Each worksheet must print on one page: shrink any that is taller than the frame."""
    frame_mm = (S.PAGE_H - S.MARGIN_TOP - S.MARGIN_BOTTOM) / mm - 2
    return f"""<script>
const frame = {frame_mm:.1f} * 96 / 25.4;
document.querySelectorAll('.worksheet').forEach(ws => {{
  const h = ws.getBoundingClientRect().height;
  if (h > frame) ws.style.zoom = (frame / h).toFixed(3);
}});
</script>"""


# ---------------------------------------------------------------------------
# CSS (colours and geometry come from style.py)
# ---------------------------------------------------------------------------

def css(lang):
    cfg = LANGUAGES[lang]
    c = {k: css_color(getattr(S, k)) for k in
         ("INK", "NAVY", "ACCENT", "ACCENT_LIGHT", "SAND", "SAND_DARK", "TAPE", "MUTED",
          "RULE")}
    boxes = "\n".join(
        f".box.{k.lower()} {{ border-left-color:{css_color(bar)}; background:{css_color(bg)}; }}"
        f" .box.{k.lower()} > b:first-child {{ color:{css_color(bar)}; }}"
        for k, (_, bar, bg) in S.BOX_STYLES.items())
    mx, mt, mb = S.MARGIN_X / mm, S.MARGIN_TOP / mm, S.MARGIN_BOTTOM / mm
    return f"""
@font-face {{ font-family: Ind; src: url('{cfg["font_regular"].as_uri()}'); font-weight: 400; }}
@font-face {{ font-family: Ind; src: url('{cfg["font_bold"].as_uri()}'); font-weight: 700; }}
@font-face {{ font-family: Lat; src: url('{LATIN_REGULAR.as_uri()}'); font-weight: 400; }}
@font-face {{ font-family: Lat; src: url('{LATIN_BOLD.as_uri()}'); font-weight: 700; }}
@page {{ size: A4; margin: {mt}mm {mx}mm {mb}mm {mx}mm; }}
@page :first {{ margin: 0; }}
html {{ font-family: Ind, Lat, sans-serif; color: {c['INK']}; font-size: 10.5pt; line-height: 1.55; }}
body {{ margin: 0; }}
svg text {{ font-family: Ind, Lat, sans-serif; }}
p {{ margin: 0 0 5pt; }}
em {{ font-style: normal; color: {c['MUTED']}; }}
h3 {{ color: {c['NAVY']}; font-size: 13pt; margin: 12pt 0 5pt; break-after: avoid; }}
h4 {{ color: {c['ACCENT']}; font-size: 9.8pt; margin: 7pt 0 2pt; break-after: avoid; }}
ul, ol {{ margin: 0 0 6pt; padding-left: 18pt; }} li {{ margin-bottom: 2.5pt; }}
.cover {{ position: relative; height: 296mm; background: {c['SAND']}; break-after: page; }}
.cover .band {{ position: absolute; top: 15%; left: 0; right: 0; height: 33%;
  background: {c['NAVY']}; border-bottom: 5px solid {c['ACCENT']}; padding: 0 22mm; color: white; }}
.cover .kicker {{ color: {c['TAPE']}; font-weight: 700; font-size: 10pt; margin-top: 16mm; }}
.cover .title {{ font-size: 40pt; font-weight: 700; line-height: 1.3; margin-top: 6mm; }}
.cover .subtitle {{ font-size: 14pt; width: 70%; margin-top: 4mm; }}
.cover .edition {{ color: {c['SAND_DARK']}; font-size: 9pt; position: absolute; bottom: 7mm; }}
.cover .items {{ position: absolute; top: 53%; left: 22mm; right: 20mm; list-style: none;
  padding: 0; font-size: 11pt; }}
.cover .items li {{ padding-left: 14pt; position: relative; margin-bottom: 5pt; }}
.cover .items li:before {{ content: ""; position: absolute; left: 0; top: 6pt; width: 6pt;
  height: 6pt; background: {c['ACCENT']}; }}
.cover .tape {{ position: absolute; bottom: 24mm; left: 0; width: 100%; height: 13mm;
  background: {c['TAPE']}; }}
.cover .byline {{ position: absolute; bottom: 10mm; left: 22mm; color: {c['MUTED']}; font-size: 9pt; }}
.chapter {{ break-before: page; }}
.opener {{ position: relative; display: flex; background: {c['NAVY']}; border-radius: 6px;
  color: white; margin-bottom: 6mm; min-height: 30mm; break-inside: avoid; }}
.opener .num {{ width: 26mm; background: {c['ACCENT']}; border-radius: 6px 0 0 6px;
  font-size: 28pt; font-weight: 700; display: flex; align-items: center; justify-content: center; }}
.opener .otext {{ padding: 4mm 6mm; flex: 1; }}
.opener .part {{ color: {c['TAPE']}; font-size: 8pt; font-weight: 700; }}
.opener h1 {{ font-size: 19pt; margin: 1mm 0; line-height: 1.35; }}
.opener .intro {{ color: {c['SAND_DARK']}; font-size: 9pt; }}
.mk {{ position: absolute; font-size: 5px; color: {c['NAVY']}; left: 2px; top: 2px; }}
table.md {{ width: 100%; border-collapse: collapse; margin: 3pt 0 9pt; font-size: 9pt;
  line-height: 1.45; }}
table.md th {{ background: {c['NAVY']}; color: white; text-align: left; }}
table.md th, table.md td {{ border: 0.5pt solid {c['RULE']}; padding: 3pt 5pt; vertical-align: top; }}
table.md tbody tr:nth-child(even) td {{ background: {c['SAND']}; }}
table.md tr {{ break-inside: avoid; }}
.box {{ border-left: 3.5pt solid; padding: 6pt 9pt 7pt; margin: 4pt 0 8pt; font-size: 10pt;
  break-inside: avoid; }}
{boxes}
figure {{ margin: 2pt 0 8pt; break-inside: avoid; }}
figure svg {{ display: block; }}
figcaption {{ text-align: center; color: {c['MUTED']}; font-size: 8pt; margin-top: 2pt; }}
.pb {{ break-after: page; }}
.toc {{ break-before: page; }}
.toc0, .toc1 {{ display: flex; }}
.toc0 {{ color: {c['ACCENT']}; font-weight: 700; font-size: 9.5pt; margin-top: 7pt;
  justify-content: space-between; }}
.toc1 {{ margin-left: 12pt; font-size: 10pt; line-height: 1.6; }}
.toc1 .dots {{ flex: 1; border-bottom: 1px dotted {c['MUTED']}; margin: 0 4pt 5pt; }}
.worksheet {{ break-inside: avoid; break-before: auto; margin-top: 4pt; }}
.worksheet + .worksheet {{ break-before: page; }}
h2.ws_title {{ color: {c['NAVY']}; font-size: 16pt; margin: 0 0 1pt; }}
p.ws_note {{ color: {c['MUTED']}; font-size: 8.5pt; }}
table.ws {{ width: 100%; border-collapse: collapse; table-layout: fixed; font-size: 8.8pt;
  line-height: 1.3; }}
table.ws.grid td, table.ws.grid th {{ border: 0.5pt solid {c['RULE']}; padding: 0 4pt; }}
table.ws.grid th {{ background: {c['NAVY']}; color: white; text-align: left; }}
table.ws.zebra tr:nth-child(odd) td {{ background: {c['SAND']}; }}
table.ws.fields td {{ border-bottom: 0.5pt solid {c['RULE']}; vertical-align: bottom; padding: 0 4pt 2pt; }}
table.ws.writebox td {{ border: 0.6pt solid {c['RULE']}; vertical-align: top; padding: 3pt 4pt; }}
.ws-drawing svg {{ display: block; }}
"""


# ---------------------------------------------------------------------------
# Pages: Chromium passes, chapter detection, header / footer stamping
# ---------------------------------------------------------------------------

def print_pdf(html_text, pdf_path, work):
    page = work / f"{pdf_path.stem}.html"
    page.write_text(html_text, encoding="utf-8")
    subprocess.run(["node", str(PRINT_JS), str(page), str(pdf_path)], check=True)


def chapter_pages(pdf_path):
    pages = {}
    count = len(PdfReader(str(pdf_path)).pages)
    for n in range(1, count + 1):
        text = subprocess.run(["pdftotext", "-f", str(n), "-l", str(n), str(pdf_path), "-"],
                              capture_output=True, text=True, check=True).stdout
        for num in re.findall(r"@@CH(\d+)@@", text):
            pages.setdefault(num, n)
    return pages


def stamp(pdf_path, src, toc, pages, lang, work):
    """Overlay running head, chapter name, page number and print note on pages 2..N."""
    reader = PdfReader(str(pdf_path))
    titles = {num: title for kind, num, title in toc if kind == "chapter"}
    starts = sorted((p, num) for num, p in pages.items())
    sheets = []
    for n in range(1, len(reader.pages) + 1):
        if n == 1:
            sheets.append('<div class="sheet"></div>')
            continue
        current = [num for p, num in starts if p <= n]
        chapter = inline(titles[current[-1]]) if current else ""
        sheets.append(f'<div class="sheet"><div class="hl">{inline(src.meta["running_head"])}</div>'
                      f'<div class="hr">{chapter}</div><div class="rule top"></div>'
                      f'<div class="rule bottom"></div><div class="pn">{n}</div>'
                      f'<div class="pr">{inline(src.meta["print_note"])}</div></div>')
    mx = S.MARGIN_X / mm
    muted, rule = css_color(S.MUTED), css_color(S.RULE)
    cfg = LANGUAGES[lang]
    html_text = f"""<!doctype html><html lang="{cfg['html_lang']}"><head><meta charset="utf-8"><style>
@font-face {{ font-family: Ind; src: url('{cfg["font_regular"].as_uri()}'); }}
@font-face {{ font-family: Ind; src: url('{cfg["font_bold"].as_uri()}'); font-weight: 700; }}
@font-face {{ font-family: Lat; src: url('{LATIN_REGULAR.as_uri()}'); }}
@page {{ size: A4; margin: 0; }} body {{ margin: 0; font-family: Ind, Lat; color: {muted}; }}
.sheet {{ position: relative; width: 210mm; height: 296.9mm; break-after: page; overflow: hidden; }}
.hl, .hr {{ position: absolute; top: 6.5mm; font-size: 7.5pt; font-weight: 700; }}
.hl {{ left: {mx}mm; }} .hr {{ right: {mx}mm; }}
.rule {{ position: absolute; left: {mx}mm; right: {mx}mm; border-top: 0.5pt solid {rule}; }}
.rule.top {{ top: 12mm; }} .rule.bottom {{ bottom: 12mm; }}
.pn {{ position: absolute; bottom: 5.5mm; width: 100%; text-align: center; font-size: 8pt; }}
.pr {{ position: absolute; bottom: 5.5mm; right: {mx}mm; font-size: 6.5pt; }}
</style></head><body>{''.join(sheets)}</body></html>"""
    stamp_pdf = work / "stamp.pdf"
    print_pdf(html_text, stamp_pdf, work)
    overlay = PdfReader(str(stamp_pdf))
    writer = PdfWriter()
    for n, page in enumerate(reader.pages):
        if n:
            page.merge_page(overlay.pages[n])
        writer.add_page(page)
    writer.add_metadata({"/Title": f'{src.meta["title"]}: {src.meta["subtitle"]}',
                         "/Author": src.meta["author"], "/Subject": src.meta["edition"],
                         "/Creator": "build_multilingual.py", "/Lang": cfg["html_lang"]})
    with open(cfg["target"], "wb") as fh:
        writer.write(fh)


def build(lang):
    cfg = LANGUAGES[lang]
    S.register_fonts()
    styles = make_styles()
    measure = make_measure(lang)
    src = Source(cfg["source"])
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        pages = None
        for _ in range(2):                         # pass 1: find pages; pass 2: fill contents
            body, toc = body_html(src, measure, styles, pages)
            page_html = (f'<!doctype html><html lang="{cfg["html_lang"]}"><head>'
                         f'<meta charset="utf-8"><style>{css(lang)}</style></head>'
                         f'<body>{body}{fit_script()}</body></html>')
            draft = work / "draft.pdf"
            print_pdf(page_html, draft, work)
            found = chapter_pages(draft)
            if found == pages:
                break
            pages = found
        if chapter_pages(draft) != pages:
            raise RuntimeError("Contents page numbers did not settle")
        # final print without the hidden chapter markers (they are absolutely
        # positioned, so removing them cannot move anything)
        final = work / "final.pdf"
        print_pdf(page_html.replace("</style>", ".mk { display: none; }</style>", 1), final, work)
        if len(PdfReader(str(final)).pages) != len(PdfReader(str(draft)).pages):
            raise RuntimeError("Final print paginated differently from the checked draft")
        stamp(final, src, toc, pages, lang, work)
    n = len(PdfReader(str(cfg["target"])).pages)
    print(f"Wrote {cfg['target']} ({n} pages, {len(pages)} chapters found)")
    if src.missing:
        print(f"UNTRANSLATED ({len(src.missing)}):", json.dumps(src.missing, ensure_ascii=False))
    return src.missing


if __name__ == "__main__":
    langs = sys.argv[1:] or ["hi", "or"]
    problems = {lang: build(lang) for lang in langs}
    sys.exit(1 if any(problems.values()) else 0)

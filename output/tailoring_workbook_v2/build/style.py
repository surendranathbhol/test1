"""Single source of design constants for the workbook: colours, fonts, sizes.

Every other module imports from here, so nothing is hard-coded twice.
"""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# ---- Page -----------------------------------------------------------------
PAGE_W, PAGE_H = A4
MARGIN_X = 18 * mm
MARGIN_TOP = 20 * mm
MARGIN_BOTTOM = 16 * mm
FRAME_W = PAGE_W - 2 * MARGIN_X
FRAME_H = PAGE_H - MARGIN_TOP - MARGIN_BOTTOM

# ---- Colours ----------------------------------------------------------------
INK = colors.HexColor("#1F2A33")          # body text
NAVY = colors.HexColor("#22313F")         # headings, bands
ACCENT = colors.HexColor("#B5523B")       # terracotta: numbers, labels, key lines
ACCENT_LIGHT = colors.HexColor("#F3DDD5")
SAND = colors.HexColor("#F7F1E8")         # figure and table background
SAND_DARK = colors.HexColor("#E9DCC8")
TAPE = colors.HexColor("#F2D27A")
MUTED = colors.HexColor("#6B7680")
RULE = colors.HexColor("#C9B9A3")
WHITE = colors.white
CLOTH_RIGHT = colors.HexColor("#D98C73")  # right side of cloth in diagrams
CLOTH_WRONG = colors.HexColor("#F1E3D3")  # wrong side / plain cloth

BOX_STYLES = {                             # highlighted boxes: (label, bar, background)
    "TIP": ("Tip", colors.HexColor("#3E7C59"), colors.HexColor("#E6F1EA")),
    "NOTE": ("Note", NAVY, colors.HexColor("#E7ECF1")),
    "SAFETY": ("Safety", colors.HexColor("#B23A3A"), colors.HexColor("#F8E3E3")),
    "CHECK": ("Check", ACCENT, ACCENT_LIGHT),
    "EXAMPLE": ("Example", colors.HexColor("#8A6D1F"), colors.HexColor("#F8EFD6")),
}

# ---- Fonts (embedded TrueType) ---------------------------------------------
_FONT_DIR = Path("/usr/share/fonts/truetype")
FONT = "WB-Sans"
FONT_BOLD = "WB-Sans-Bold"
FONT_ITALIC = "WB-Sans-Italic"
FONT_TITLE = "WB-Serif-Bold"

_FONT_FILES = {
    FONT: "dejavu/DejaVuSans.ttf",
    FONT_BOLD: "dejavu/DejaVuSans-Bold.ttf",
    FONT_ITALIC: "liberation/LiberationSans-Italic.ttf",   # no DejaVu oblique installed
    FONT_TITLE: "dejavu/DejaVuSerif-Bold.ttf",
}


def register_fonts():
    """Register and embed the workbook fonts (call once before building)."""
    for name, filename in _FONT_FILES.items():
        pdfmetrics.registerFont(TTFont(name, str(_FONT_DIR / filename)))
    pdfmetrics.registerFontFamily(FONT, normal=FONT, bold=FONT_BOLD,
                                  italic=FONT_ITALIC, boldItalic=FONT_BOLD)


# ---- Type sizes -------------------------------------------------------------
SIZE_BODY = 10.5
SIZE_SMALL = 8.5
SIZE_TABLE = 9
SIZE_H3 = 13
SIZE_H4 = 9.5
SIZE_CHAPTER = 22
LEADING = 1.34          # line height multiplier

# ---- Shared text ------------------------------------------------------------
RUNNING_HEAD = "LEARN TAILORING"
PRINT_NOTE = "Print at 100% / actual size on A4"

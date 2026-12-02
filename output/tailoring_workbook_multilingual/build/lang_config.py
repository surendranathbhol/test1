"""Per-language settings for the translated editions (the only language-specific code)."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT_DIR = HERE.parent
FONT_DIR = HERE / "fonts"
LATIN_FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")   # Latin letters, ½ ¼ ⅛ etc.

LANGUAGES = {
    "hi": {
        "name": "Hindi",
        "html_lang": "hi",
        "source": OUT_DIR / "hindi_translation_source.md",
        "target": OUT_DIR / "learn_tailoring_india_hindi.pdf",
        "font_regular": FONT_DIR / "NotoSansDevanagari-Regular.ttf",
        "font_bold": FONT_DIR / "NotoSansDevanagari-Bold.ttf",
        "script_range": r"ऀ-ॿ",
    },
    "or": {
        "name": "Odia",
        "html_lang": "or",
        "source": OUT_DIR / "odia_translation_source.md",
        "target": OUT_DIR / "learn_tailoring_india_odia.pdf",
        "font_regular": FONT_DIR / "NotoSansOriya-Regular.ttf",
        "font_bold": FONT_DIR / "NotoSansOriya-Bold.ttf",
        "script_range": r"଀-୿",
    },
}

LATIN_REGULAR = LATIN_FONT_DIR / "DejaVuSans.ttf"
LATIN_BOLD = LATIN_FONT_DIR / "DejaVuSans-Bold.ttf"

# Hindi Edition — Translation Quality Report

**File:** `learn_tailoring_india_hindi.pdf` (63 pages, A4)
**Source:** `hindi_translation_source.md`, translated from `output/tailoring_workbook_v2/workbook_v2_content.md` (English Version 2)
**Date:** 2026-12-01

> **Important limitation.** The translator was an AI. **No independent native-speaker or tailoring-expert review has been done.** Read this report as a self-check, not a certification. Before selling, have a Hindi-speaking tailoring teacher read the book once; chapters 3, 7, 14, 16 and 20 matter most.

## 1. Coverage

| Item | English V2 | Hindi | Result |
|---|---:|---:|---|
| Chapters (with part headings) | 25 (7 parts) | 25 (7 parts) | Complete; same numbering |
| Diagrams | 24 | 24 | Same order; every label translated |
| Worksheets and order-book pages | 15 | 15 | Same order; every field translated |
| Table rows | 411 | 411 | Match |
| Numbered steps, bullets, tip/note/safety/check/example boxes | 229 | 229 | Match |
| Diagram and worksheet strings | 418 | 418 translated | The build stops if any string is untranslated: 0 missing |

## 2. Language approach
- Everyday spoken Hindi, short sentences, polite instructions (करें / रखें / काटें).
- Common tailoring words kept as Indian tailors say them: कटिंग, मार्जिन, हेम, डार्ट, पाइपिंग, ट्रायल, आर्महोल, बस्ट, कली, मोहरी, चाक, नाड़ा, तुरपाई, बखिया, चुन्नट, अस्तर, पन्ना.
- The English term appears in brackets the first time it matters, for example धागे की दिशा (Grain), तिरछी दिशा (Bias), मार्जिन (सिलाई के लिए अतिरिक्त कपड़ा, Seam allowance).
- Your suggested terms were followed: नाप, कपड़ा, सिलाई, कटिंग, सिलाई मशीन, and margin explained as "सिलाई के लिए अतिरिक्त कपड़ा". **Exception:** for *hemming* (the hand stitch) I used the tailors' word **तुरपाई**, because it is the standard term. The longer description is used where hems are explained.

### Key terminology (used consistently throughout)
| English | Hindi used |
|---|---|
| Measurement | नाप |
| Ease | ढीलापन (Ease) |
| Seam allowance | मार्जिन (सिलाई के लिए अतिरिक्त कपड़ा) |
| Seam | सिलाई (Seam) |
| Stitch (one) | टाँका |
| Selvedge | किनारा (Kinara / Selvedge) |
| Grain / Bias | धागे की दिशा / तिरछी दिशा |
| Right / wrong side | सीधी तरफ़ / उल्टी तरफ़ |
| Sleeve | आस्तीन |
| Fold | मोड़ |
| Tacking | कच्चा टाँका |
| Iron | प्रेस (इस्त्री) |
| Petticoat panel | कली |

## 3. Checks done

| Check | Method | Result |
|---|---|---|
| Every number, fraction and unit kept | Script compares the multiset of numbers per chapter (English vs Hindi) | Identical in 24 of 25 chapters. Ch. 6: "1 yard / 1 gaj" became "1 गज़ / Yard" (the same unit, named once). No value changed |
| Worked examples (petticoat, kurta, blouse, cloth) | Same numbers as the English, which were re-calculated in the English QA | Pass |
| Measurement numbering (1–26 ladies, 1–20 gents) | The figure, Ch. 7 tables, personal record and both customer cards use the same Hindi labels from one dictionary | Pass |
| Spelling and grammar | Manual read-through; nukta forms (ज़, फ़, ड़) used consistently | Self-checked. No automated Hindi spell-checker was available |
| Units | इंच, सेमी, मिमी, मीटर; digits 0–9 as you chose | Pass |
| Fonts | `pdffonts`: Noto Sans Devanagari (regular and bold) and DejaVu Sans (Latin letters, fractions), all embedded | Pass |
| Rendering | Every page rendered to PNG and inspected. Conjuncts (क्ष, त्र, द्ध), matras and reph render correctly | Pass |
| Layout | No text overflow. Every worksheet fits on one page. TOC page numbers taken from the actual PDF | Pass |

## 4. Known limitations
1. **No native-speaker review** (see the top).
2. Some sentences are long where the English was long (for example the blouse-drafting rules). They are accurate, but a native editor may want to split them.
3. Inside diagrams, long labels are shrunk to at most 72% of the English size so they fit. The smallest labels (about 5 pt) are readable in print, but small on a phone.
4. The technical-drawing worksheet is scaled slightly (zoom) to fit one page, so its title is smaller than on other worksheets.
5. "मैं कर सकती/सकता हूँ" in the progress tracker uses both gender forms, because Hindi verbs change with gender.
6. The word list (Ch. 25) keeps the English alphabetical order, so the Hindi terms are not in Hindi alphabetical order.

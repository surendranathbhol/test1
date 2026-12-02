# Translation Comparison Report — English V2 · Hindi · Odia

**Date:** 2026-12-01

## 1. Editions

| | English (source) | Hindi | Odia |
|---|---|---|---|
| File | `../tailoring_workbook_v2/learn_tailoring_india_english_v2.pdf` | `learn_tailoring_india_hindi.pdf` | `learn_tailoring_india_odia.pdf` |
| Cover title | Learn Tailoring | आसान सिलाई सीखें | ସହଜରେ ସିଲେଇ ଶିଖନ୍ତୁ |
| Pages | 64 | 63 | 63 |
| Page size | A4 | A4 | A4 |
| Build | ReportLab | Chromium (HTML → PDF) | Chromium (HTML → PDF) |
| Fonts (all embedded) | DejaVu, Liberation | Noto Sans Devanagari + DejaVu | Noto Sans Oriya + DejaVu |
| Author | Jayashree Jagadev | जयश्री जगदेव (Jayashree Jagadev) | ଜୟଶ୍ରୀ ଜଗଦେବ (Jayashree Jagadev) |

The page counts differ by one only because of text length and page breaks. The content is the same.

## 2. Content coverage (checked by script)

| Element | English | Hindi | Odia |
|---|---:|---:|---:|
| Parts | 7 | 7 | 7 |
| Chapters | 25 | 25 | 25 |
| Diagrams (same drawings, translated labels) | 24 | 24 | 24 |
| Worksheets and order-book pages | 15 | 15 | 15 |
| Table rows | 411 | 411 | 411 |
| Steps, bullets and highlighted boxes | 229 | 229 | 229 |
| Diagram and worksheet text strings | 418 | 418 | 418 |
| Numbers per chapter identical to English | — | 24 of 25 (*) | 24 of 25 (*) |

(*) Ch. 6: "36 inches = 1 yard / 1 gaj" is written "1 गज़ / Yard" and "1 ଗଜ / Yard": one unit with two names. No measurement, calculation or instruction changed.

**Chapters translated (both languages):** 1 Welcome · 2 Tools · 3 Sewing machine · 4 Needles and thread · 5 Cloth · 6 Reading the tape · 7 Body measurements · 8 Size charts · 9 Ease and margins · 10 Cloth to buy · 11 Patterns · 12 Marking and cutting · 13 Cutting mistakes · 14 Hand stitches · 15 Machine practice · 16 Seams · 17 Darts, pleats, gathers · 18 Necks, hems, closures · 19 Stitching problems · 20 Six projects (incl. the blouse by measurement) · 21 Trial and alterations · 22 Finishing and care · 23 Worksheets · 24 Business and order book · 25 Word list. Plus the cover, welcome page, copyright and contents.

## 3. Terminology consistency

| Concept | English | Hindi | Odia |
|---|---|---|---|
| Measurement | measurement | नाप | ମାପ |
| Seam allowance | margin | मार्जिन | ମାର୍ଜିନ୍ |
| Ease | ease | ढीलापन | ଢିଲା |
| Selvedge | kinara | किनारा | ଧଡ଼ି |
| Grain / bias | grain / bias | धागे की दिशा / तिरछी दिशा | ସୂତାର ଦିଗ / ତେରଛା ଦିଗ |
| Sleeve | sleeve | आस्तीन | ହାତ |
| Hand hemming | turpai | तुरपाई | ତୁରୁପ |
| Tacking | kaccha | कच्चा टाँका | କଞ୍ଚା ଟାଙ୍କ |
| Petticoat panel | kali | कली | କଳି |
| Trial | trial | ट्रायल | ଟ୍ରାଏଲ୍ |

Diagram labels and worksheet fields come from one dictionary per language (the `@t` lines). The same English label is therefore always translated the same way, in every diagram, worksheet and customer card.

## 4. Issues found and corrected

| Issue | Fix |
|---|---|
| ReportLab (the English build tool) broke Devanagari and Odia vowel signs, and dropped Latin letters next to Indic text | Translated editions are built with Chromium, which shapes Indic text correctly |
| Later diagrams reused the first diagram's clip area, which cut off the background of the body figure | Unique SVG ids per diagram |
| Diagrams were drawn at 75% width | Fixed scaling to the full column |
| The order sheet ran onto a second page | Worksheets are automatically scaled to fit one page |
| The write-in boxes showed a thick dark left edge (CSS class clash) | Class renamed |
| Odia "Done" header did not fit its column | Shortened to ଶେଷ |
| Hindi "कपड़ा बहुत छोटा या छोटा-लंबाई का बनता है" read awkwardly | Rewritten as "कपड़ा तंग या छोटा बनता है" |

## 5. What changed in the English project
- `figures.py`: the shared label helper `text()` gained an optional **capture mode**, so the same 24 drawings can be reused with translated labels. You approved this change. `worksheets.py`: two direct label calls now go through that same helper.
- **Proof of no visible change:** the English PDF was rebuilt with and without the change, and all 64 pages were compared pixel by pixel: 0 differences. The English *source text* was not touched.
- **Note:** this check rebuilt `learn_tailoring_india_english_v2.pdf`. Its pages are visually identical, but the file's internal timestamps (and so its checksum) differ from the copy you downloaded earlier. Your downloaded copy is still valid.
- The original v1 PDF is untouched.

## 6. Remaining limitations (both languages)
1. **No independent native-speaker or tailoring-expert review**, especially for Odia (see the language reports).
2. The blouse and kurta drafting formulas are inherited from the English edition, which has not been test-sewn (see the English quality report).
3. The salwar project is not included (as in English V2).
4. The smallest diagram labels are tiny on phone screens. The A4 print size is fine.
5. The word lists keep the English alphabetical order.

## 7. Rebuild
```bash
cd output/tailoring_workbook_multilingual/build && python3 build_multilingual.py hi or
```
Requirements: Python with ReportLab and pypdf, Node with Playwright (the Chromium is pre-installed here), poppler `pdftocairo` and `pdftotext`. The fonts are in `build/fonts/` (SIL Open Font License, `OFL.txt` included).

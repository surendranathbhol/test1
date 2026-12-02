# Workbook V2: Quality Report

**File:** `learn_tailoring_india_english_v2.pdf` (64 pages, A4, 595 × 842 pt)
**Built by:** `build/build_workbook_v2.py`, which reads `workbook_v2_content.md`
**QA date:** 2026-12-01

## 1. Content quality assessment
Scores use the same rubric as report 04. They are my professional judgment, not customer ratings.

| Category | Weight | v1 | v2 | Reason |
|---|---:|---:|---:|---|
| Content quality and accuracy | 20% | 7.0 | 8.0 | Formula fixes, consistent measurement numbering, arithmetic checks in the text |
| Beginner learning experience | 20% | 6.5 | 8.0 | 8-week plan, step diagrams, mistakes and practice blocks, self-checks |
| Practical usefulness | 15% | 6.5 | 8.0 | Blouse drafting, alterations, 15 printable forms |
| Illustrations and visual quality | 15% | 4.5 | 6.5 | 24 original instructional diagrams; still simple line art, no photos |
| Content completeness | 10% | 5.0 | 7.0 | Zip, buttonhole, curves and blouse added; salwar still missing |
| PDF design and presentation | 10% | 7.0 | 8.0 | Cover, contents, part/chapter openers, headers, embedded fonts |
| Market competitiveness | 10% | 5.5 | 7.0 | Closes the biggest gap (blouse drafting); still English only |
| **Weighted total** | | **6.1** | **7.6** | |

## 2. Technical accuracy checks

### Arithmetic in the worked examples
Every worked example was recomputed with a script.

| Check | Result |
|---|---|
| Petticoat: (30 + 4) ÷ 6 = 5⅔; + 1 = 6⅔; bottom 12⅔ | Correct (corrected in this QA pass from 5⅝) |
| Petticoat hip check: (5⅔ + 1.2) × 6 = 41.2 ≥ 38 + 3 | Passes; the text says "just passes" |
| Waistband: 6 × 5⅔ + 1 = 35 | Correct |
| Kurta: 4 × (36 ÷ 4 + 1) = 40 = bust + 4 (matches the ease table) | Correct |
| Pyjama: B = 11, C = 12 below B, D = 12½, F = 7 | Correct |
| Blouse bust ease: 2 × 9½ + 2 × 9¼ = 37½ = 36 + 1½ (table: 1–1½) | Correct |
| Blouse under bust: 4 × 7¾ = 31 = 30 + 1 (table: ½–1) | Correct |
| Blouse front waist 9¼, back waist 8½ (both including darts) | Correct |
| Blouse side seams: back 14 − 8 = 6; front 6½ − ½ dart = 6 | Correct |
| Blouse sleeve: cap 4¼, underarm 6¼, bottom 6, length 7 | Correct |
| Cloth for the kurta: (87 + 19½) × 1.1 ÷ 39.37 = 2.98 m, so "about 3 m" | Correct |
| Unit conversions (⅛ = 3 mm, ½ = 1.3 cm, 36 = 91.4 cm, 1 m = 39⅓ inches) | Correct (rounded) |

### Terminology and method
| Check | Result |
|---|---|
| Tailoring terms (kinara, panna, mohri, kali, turpai, kaccha, chunnat, patti, astar) | Verified against the v1 glossary. Each is defined in Ch 25 with chapter references |
| Needle sizes (9/11 = 65/75, 14 = 90, 16 = 100, 18 = 110) | Match the standard Singer/metric equivalence |
| French seam order (wrong sides together, ¼", trim ⅛", turn, ¼") | Standard method |
| Dart (stitch from the wide end, last stitches on the fold, tie off without reversing) | Standard method |
| Clipping inward curves and notching outward curves | Standard method |
| Buttonhole length = button width + thickness + ⅛" | Common rule |
| Measurement numbering: the figure, Ch 7 tables, personal record and both customer cards use identical numbers | Verified by checking the shared lists in `worksheets.py` against the Ch 7 tables |

### Professional judgment (not independently verified)
These formulas are disclosed in the text as "one simple beginner method":
- the blouse draft (chest line = armhole ÷ 2 + ½; cap = armhole ÷ 4 + ½; dart sizes);
- the kurta armhole scoop.

**They have not been test-sewn.** The book tells learners to make the first blouse in cheap cotton and take a trial. **I recommend you sew the bust-34 and bust-38 versions before selling.**

## 3. Structure checks
| Check | Result |
|---|---|
| Chapters logically ordered (start → measure → pattern/cut → stitch → projects → practice → business) | Yes, 7 parts and 25 chapters |
| Table of contents vs actual pages | All 25 entries match (checked by script); part headings show their first page |
| Page numbering | Continuous from 2 to 64 (the cover is unnumbered) |
| Grammar and spelling | Manual read-through in simple Indian/British English. No automated spell-checker was available |
| Every figure is referenced and matches its text | 24 of 24 diagrams. The drafts are plotted from the same numbers as the tables |
| Original content omitted by accident | Compared section by section with v1 (see the change log §2). Nothing useful was dropped. The quick-numbers sheet and the duplicate forms were removed deliberately |

## 4. Visual inspection
All pages were rendered to PNG and inspected in 7 rounds. Problems found and fixed:

| Problem found | Fix |
|---|---|
| Running header showed the previous chapter | Header drawn at page end; reset on every build pass |
| Contents spilled onto a separate page | Tighter TOC spacing |
| Curved-seam diagram: a background rectangle covered the text below it | Redrawn as a half-disc |
| Machine figure: the note overlapped badge 2 | Note moved |
| 6 pages held only 1–3 lines (orphans) | Headings and labels kept with their next block; some figures resized; duplicated content removed |
| Order sheet spilled onto a second page | Row heights reduced so it fits one page |
| Kurta table header "Point" broke into "Poin / t" | Columns are never narrower than their longest word |
| Blouse hook flap drawn above the neckline | Drawn from the CF neck point down only |
| Part pages in the TOC were one page early | Part marker placed after the page break |
| Body figure note overlapped the "FRONT" label | Moved to the bottom-right |
| Fonts: Helvetica was referenced by bullets and tables | Bullet and table fonts set. All visible text now uses embedded DejaVu/Liberation fonts |

### Final state
- 64 pages.
- No blank pages and no text overflow.
- Two pages are about 30% full (the natural ends of chapters 2 and 13).
- Every worksheet fits on one page.
- Body text is 10.5 pt and tables 9 pt, readable on A4 and on a phone when zoomed.

## 5. Remaining limitations
1. **Salwar project not included** (see the change log §6).
2. **Formulas not test-sewn** (the blouse and the kurta armhole). Sew them before selling.
3. **No photographs.** All visuals are simple vector line drawings. They are accurate, but less rich than photo-led competitors such as DK.
4. **A4 portrait only.** It is readable on phones with zoom, but there is no reflowable mobile edition.
5. **Author and contact:** the author is set to Jayashree Jagadev. On request, the book has no support contact line.
6. **One unused Helvetica font resource** remains declared in the PDF. No text is drawn with it, so it does not affect display or printing.
7. **Not printed on paper.** Print scale was not tested on a physical printer. The worksheets are designed for 100% scale.
8. **Hand-drawn diagram simplicity:** the machine is generic. The text tells readers to check their own machine's manual.

## 6. How to rebuild
```bash
cd output/tailoring_workbook_v2/build && python3 build_workbook_v2.py
```
Requires ReportLab 5.x and the DejaVu and Liberation fonts.

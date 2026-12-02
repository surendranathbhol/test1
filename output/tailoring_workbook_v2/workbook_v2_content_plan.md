# Workbook V2 — Content Improvement Plan (for approval)

Inputs: the original PDF (55 pp) and reports 01–07 in `market_research/`.
The original PDF is not modified. The v2 PDF is a new file.

## 1. Guiding decisions
- **Target:** about 80–90 A4 pages. Every new page must fix a weakness or a complaint listed in report 01 or report 03. No filler pages.
- **Repeated forms:** each form is printed **once** in v2, with the note "photocopy as needed". In v1, 10 pages were repeated order forms.
- **Teaching format:** every core technique uses the same 8-part block: *What · Why · You need · Steps · Example · Common mistakes · Tips · Practice*.
- **Units:** see question Q1. My recommendation is **inches + cm side by side** (for example "1 inch (2.5 cm)"), with the drafting formulas worked in inches. The reason: Indian tailors, tapes and customers use inches, and v1 and the research reports were built on that.
- **Illustrations:** these are original vector drawings made in code. Each one shows exactly what the step text says. No decorative images.
- **Fonts:** embedded (DejaVu Sans / Liberation). This fixes the v1 issue of fonts not being embedded.
- **No claims of certification.** There will be an author/brand page with a placeholder name for you to fill in.

## 2. Structure (the 35 suggested topics, merged into 7 parts and 24 chapters)

| Part | Ch | Title | Source | Main changes |
|---|---|---|---|---|
| 1 Start | 1 | Welcome and your learning path | v1 §1 | 8-week plan, safety box (new, NSDC N1950) |
| | 2 | Tools | v1 §2 | **Labelled drawing of each tool** |
| | 3 | The sewing machine | v1 §3 | **Labelled machine diagram, numbered threading path, bobbin winding**, tension test |
| | 4 | Needles and thread | v1 §3 table | Kept and expanded |
| | 5 | Cloth: types, grain, preparing | v1 §6 + grain | **Grain/bias diagram**, shrink test |
| 2 Measure | 6 | Reading the tape and units | v1 §1 | Kept |
| | 7 | Taking body measurements | v1 §4 | **Every measurement on the cards is taught, numbered on the figure** (fixes the mismatch) |
| | 8 | Size charts | v1 §5 | Labelled "approximate", gents collar sizes rechecked |
| | 9 | Ease and margins | v1 §7 | Kept, plus a worked example |
| | 10 | How much cloth to buy | v1 §6 | Metre table kept, plus a calculator worksheet |
| 3 Draft and cut | 11 | Paper patterns and drafting basics | new | Square lines, curves, notches, grainline, labelling a pattern |
| | 12 | Marking and cutting | v1 §8 | Fold diagrams enlarged, notches added, checklist |
| | 13 | Ten cutting mistakes | v1 §13 part | Moved here |
| 4 Stitch | 14 | Hand stitches | v1 §9 | **Step frames for each stitch** (needle in/out) |
| | 15 | Machine practice | v1 §3 | Paper drill sheets (printable) |
| | 16 | Seams and edge finishes | v1 §9 | **French seam in 4 steps**, clipping and notching curves, understitching |
| | 17 | Shaping: darts, pleats, gathers | v1 §9 | Dart marking and stitching sequence |
| | 18 | Necks, hems and closures | v1 §9 | **Piping in 4 steps**, facing, hem, hooks and buttons, **zip, machine buttonhole** (new) |
| | 19 | Stitching problems and fixes | v1 §3 table | Kept and expanded |
| 5 Projects | 20 | Bag → petticoat → pyjama → kurta → **salwar (new)** → **saree blouse by measurement (new, 2-dart, front hooks)** | v1 §10 | Formula fixes (petticoat hip check, waistband), kurta armhole shaping, cutting layouts, self-check box per project |
| | 21 | Trial, fitting and simple alterations | v1 §11 | **Wrinkle sketches**, **alterations (new, NSDC N1949)** |
| | 22 | Finishing, ironing, care and quality check | v1 §12 | Kept and shortened, plus a quality checklist |
| 6 Practice | 23 | Worksheets | new | Personal measurements · customer form · cloth calculator · cutting checklist · stitch practice tracker · quality inspection · progress tracker |
| 7 Business | 24 | Your home tailoring business | v1 §13–14 | Order process, costing a garment, rate card, order list, customer cards, order sheet (one of each) |
| | — | Word list (cross-referenced) and notes | v1 §15 | Page references added |

## 3. Accuracy items to fix (from report 01)
Petticoat hip check (excluding margins) and waistband = panel tops · state that the pyjama front and back are the same · kurta armhole scoop depth · gents size chart · teach every card field · French seam and piping steps.

## 4. Build approach
- One new Python/ReportLab script: shared style constants (colours, fonts, sizes in one place), reusable helpers (chapter opener, technique block, tip box, table, worksheet, drawing primitives), and content loaded from `workbook_v2_content.md` so that the text and the PDF cannot drift apart.
- QA: render every page to PNG, inspect visually, fix, and repeat. The report lists any limits that remain.

## 5. Deliverables (in `output/tailoring_workbook_v2/`)
`learn_tailoring_india_english_v2.pdf`, `workbook_v2_content.md`, `workbook_v2_change_log.md`, `workbook_v2_quality_report.md`, and the build script.
Nothing will be committed.

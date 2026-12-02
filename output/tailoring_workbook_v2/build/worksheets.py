"""Printable worksheets and order-book pages.

Each worksheet is one A4 page built from the same `form_table` helper, so
all forms share one look. Measurement lists come from MEASURE_LADIES /
MEASURE_GENTS, which use the same numbers as Chapter 7 and the body figure.
"""
from reportlab.lib.units import mm
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table, TableStyle

import style as S
from figures import text

MEASURE_LADIES = [
    "Height", "Shoulder", "Upper chest", "Bust", "Under bust (blouse waist)", "Waist",
    "Hip (seat)", "Shoulder to bust point", "Bust point to bust point", "Front length",
    "Back length", "Blouse length", "Kurta length", "Armhole round", "Sleeve length",
    "Upper arm round", "Elbow round", "Sleeve bottom round", "Front neck depth",
    "Back neck depth", "Waist to floor", "Salwar / pant length", "Thigh round", "Knee round",
    "Calf round", "Ankle round / mohri"]

MEASURE_GENTS = [
    "Height", "Neck / collar round", "Shoulder", "Chest", "Stomach", "Shirt length",
    "Kurta length", "Sleeve length, full", "Sleeve length, half", "Upper arm round",
    "Cuff / wrist round", "Pant waist", "Hip (seat)", "Pant length", "Inside leg",
    "Thigh round", "Knee round", "Bottom round (mohri)", "Rise", "Pyjama length"]

CUTTING_CHECKLIST = [
    "Cloth washed (if cotton/rayon), dried and ironed",
    "Right side and wrong side found; wrong side marked",
    "Cloth folded wrong side out, kinaras level",
    "All measurements checked against the customer card",
    "Biggest piece placed first; grainlines parallel to the kinara",
    "One-way print / nap: all pieces facing the same way",
    "Checks or stripes matched at side seams and centre",
    "Stitching lines drawn, then margins drawn outside them",
    "Notches and dart points marked",
    "Pairs (sleeves, fronts) placed on double cloth",
    "Pins placed inside the margin",
    "Scissors sharp; cloth flat on the table",
]

QUALITY_CHECKLIST = [
    "Measurements of the finished garment match the order sheet",
    "Seams straight, even, and locked at both ends",
    "All cut edges finished (interlock, zigzag or turned)",
    "Neck lies flat; piping or facing even and not stretched",
    "Darts point correctly and are pressed",
    "Sleeves the same length; armholes smooth",
    "Hem level all round; depth even",
    "Hooks, buttons, zip work smoothly and are secure",
    "No loose threads, tacking stitches or chalk marks",
    "Pressed inside and outside; folded neatly",
]

PROGRESS_SKILLS = [
    "Read the inch tape correctly", "Thread the machine and wind a bobbin",
    "Stitch straight lines and corners on paper", "Lock stitches at start and end",
    "Take the 26 ladies measurements", "Work out ease and margins",
    "Calculate cloth needed", "Draw a paper pattern with all marks",
    "Mark and cut on grain", "Six hand stitches", "Plain, French, double-stitched seams",
    "Clip and notch curves", "Dart", "Piping and facing", "Hem", "Hooks and buttons",
    "Zip", "Project 1: bag", "Project 2: petticoat", "Project 3: pyjama",
    "Project 4: kurta", "Project 5/6: saree blouse", "Take a trial and mark changes",
    "One simple alteration",
]

RATE_ITEMS = [
    "Saree blouse, plain", "Saree blouse, designer", "Petticoat", "Kurta / kameez", "Salwar",
    "Churidar", "Pant / palazzo", "Full suit (kurta + bottom)", "Lehenga", "Child's frock",
    "Gents' shirt", "Gents' pant", "Fall and pico", "Alteration",
]


# ---------------------------------------------------------------------------
# Shared builders
# ---------------------------------------------------------------------------

def _grid_style(header=True, zebra=False):
    cmds = [
        ("FONT", (0, 0), (-1, -1), S.FONT, S.SIZE_TABLE),
        ("TEXTCOLOR", (0, 0), (-1, -1), S.INK),
        ("GRID", (0, 0), (-1, -1), 0.5, S.RULE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]
    if header:
        cmds += [("BACKGROUND", (0, 0), (-1, 0), S.NAVY),
                 ("TEXTCOLOR", (0, 0), (-1, 0), S.WHITE),
                 ("FONT", (0, 0), (-1, 0), S.FONT_BOLD, S.SIZE_TABLE)]
    if zebra:
        cmds.append(("ROWBACKGROUNDS", (0, 1), (-1, -1), [S.WHITE, S.SAND]))
    return TableStyle(cmds)


def form_table(header, rows, col_ratios, row_h=7 * mm, zebra=True, header_row=True):
    """Ruled table for writing in. `rows` may contain fixed text in any column."""
    total = sum(col_ratios)
    widths = [S.FRAME_W * r / total for r in col_ratios]
    data = ([header] if header_row else []) + rows
    heights = ([7 * mm] if header_row else []) + [row_h] * len(rows)
    t = Table(data, colWidths=widths, rowHeights=heights, repeatRows=0)
    t.setStyle(_grid_style(header_row, zebra))
    return t


def ws_title(st, title, note=""):
    out = [Paragraph(title, st["ws_title"])]
    if note:
        out.append(Paragraph(note, st["ws_note"]))
    out.append(Spacer(1, 3 * mm))
    return out


def fields_line(st, labels):
    """A row of 'Label: ______' fields spread across the page."""
    cells = [[Paragraph(f"<b>{lab}</b>", st["cell"]) for lab in labels]]
    t = Table(cells, colWidths=[S.FRAME_W / len(labels)] * len(labels), rowHeights=[9 * mm])
    t.setStyle(TableStyle([("FONT", (0, 0), (-1, -1), S.FONT, S.SIZE_TABLE),
                           ("LINEBELOW", (0, 0), (-1, -1), 0.5, S.RULE),
                           ("VALIGN", (0, 0), (-1, -1), "BOTTOM")]))
    return t


def checklist(items, extra_cols=("Done",), row_h=8 * mm):
    rows = [[str(i + 1), item] + [""] * len(extra_cols) for i, item in enumerate(items)]
    return form_table(["No.", "Check"] + list(extra_cols), rows,
                      [0.6, 8] + [1.2] * len(extra_cols), row_h=row_h)


def blank_box(st, label, height):
    t = Table([[Paragraph(f"<b>{label}</b>", st["cell"])]], colWidths=[S.FRAME_W],
              rowHeights=[height])
    t.setStyle(TableStyle([("FONT", (0, 0), (-1, -1), S.FONT, S.SIZE_TABLE),
                           ("BOX", (0, 0), (-1, -1), 0.6, S.RULE),
                           ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return t


# ---------------------------------------------------------------------------
# Worksheets
# ---------------------------------------------------------------------------

def ws_personal(st):
    rows = [[str(i + 1), m, "", "", ""] for i, m in enumerate(MEASURE_LADIES)]
    return ws_title(st, "Personal Measurement Record",
                    "Numbers match Chapter 7. Inches, with cm if you like. Fit liked: "
                    "tight / normal / loose") + [
        fields_line(st, ["Name:", "Date:", "Measured by:"]), Spacer(1, 3 * mm),
        form_table(["No.", "Measurement", "1st time", "2nd time", "Final"], rows,
                   [0.6, 5, 1.6, 1.6, 1.6], row_h=6.7 * mm)]


def ws_cloth_calc(st):
    rows = [["Garment", ""], ["Cloth width (panna)", "36 / 44 / 58 inch"],
            ["Length of the biggest piece + margins (A)", ""],
            ["How many times it goes down the cloth (B)", ""], ["A x B", ""],
            ["Sleeves / smaller pieces (C)", ""], ["Facings, piping, pockets (D)", ""],
            ["Total inches (A x B + C + D)", ""], ["Add 10% for shrinkage and mistakes", ""],
            ["Total in metres (inches ÷ 39⅓)", ""], ["Extra for checks / one-way print", ""],
            ["Metres to buy", ""]]
    worked = [["Kurta, 44-inch cloth", "Front + back: 43½ x 2 = 87"],
              ["Sleeves side by side", "19½"], ["Total", "106½ inches + 10% = 117"],
              ["Metres", "117 ÷ 39⅓ = about 3 m"]]
    return ws_title(st, "Cloth Requirement Calculator",
                    "Lay out the paper pattern pieces inside a space as wide as the cloth.") + [
        form_table(["Step", "Your numbers"], rows, [5, 4], row_h=9 * mm),
        Spacer(1, 6 * mm), Paragraph("<b>Worked example (Chapter 10)</b>", st["cell"]),
        Spacer(1, 2 * mm),
        form_table(["Step", "Numbers"], worked, [5, 4], row_h=7 * mm, zebra=False),
        Spacer(1, 6 * mm), blank_box(st, "Sketch your layout here", 55 * mm)]


def ws_cutting_checklist(st):
    return ws_title(st, "Cutting Preparation Checklist",
                    "Go through every line before the scissors touch the cloth.") + [
        fields_line(st, ["Garment:", "Customer / order no.:", "Date:"]), Spacer(1, 4 * mm),
        checklist(CUTTING_CHECKLIST, row_h=11 * mm), Spacer(1, 6 * mm),
        blank_box(st, "Pieces to cut (name x number)", 45 * mm)]


def ws_paper_drill(st):
    from reportlab.platypus import Flowable

    class Drill(Flowable):
        def wrap(self, aw, ah):
            self.w, self.h = S.FRAME_W, 205 * mm
            return self.w, self.h

        def draw(self):
            c = self.canv
            c.setStrokeColor(S.INK)
            c.setLineWidth(0.8)
            y = self.h - 8 * mm
            for _ in range(6):                      # straight lines
                c.line(0, y, self.w, y)
                y -= 10 * mm
            c.setDash(3, 2)
            for k in range(4):                      # wavy curves
                p = c.beginPath()
                p.moveTo(0, y)
                for s in range(8):
                    x0 = s * self.w / 8
                    p.curveTo(x0 + self.w / 32, y + 6 * mm, x0 + self.w / 16 - self.w / 32,
                              y + 6 * mm, x0 + self.w / 16, y)
                    p.curveTo(x0 + self.w / 16 + self.w / 32, y - 6 * mm,
                              x0 + self.w / 8 - self.w / 32, y - 6 * mm, x0 + self.w / 8, y)
                c.drawPath(p, stroke=1, fill=0)
                y -= 16 * mm
            c.setDash()
            size = 40 * mm                           # squares for corners
            for k in range(4):
                c.rect(k * (size + 6 * mm), 4 * mm, size, size, stroke=1, fill=0)
                c.circle(k * (size + 6 * mm) + size / 2, 4 * mm + size / 2, size / 4)
            text(c, 0, self.h - 4 * mm, "Straight lines: keep the needle on the line", size=7,
                 color=S.MUTED)

    return ws_title(st, "Machine Practice: Paper Drill Sheet",
                    "Stitch with no thread. Straight lines, then curves, then squares "
                    "(needle down, lift foot, turn) and circles.") + [Drill()]


def ws_stitch_tracker(st):
    skills = ["Running stitch", "Tacking", "Back stitch", "Hemming (turpai)", "Overcast",
              "Buttonhole stitch", "Machine: straight lines", "Machine: corners",
              "Plain seam", "French seam", "Double-stitched seam", "Clipping curves",
              "Dart", "Gathers", "Piping", "Hem", "Hook and eye", "Button and buttonhole",
              "Zip"]
    rows = [[s, "", "", "", ""] for s in skills]
    return ws_title(st, "Stitching Practice Tracker",
                    "Score each try: 1 = needs work, 2 = fair, 3 = neat. Aim for 3 before "
                    "using customer cloth.") + [
        form_table(["Skill", "Try 1", "Try 2", "Try 3", "Date of 3"], rows,
                   [4.2, 1.2, 1.2, 1.2, 1.6], row_h=9.5 * mm)]


def ws_project_record(st):
    rows = [["", "", "", "", ""] for _ in range(14)]
    return ws_title(st, "My Project Record",
                    "Write after every project. The 'better next time' column is the most "
                    "important.") + [
        form_table(["Project", "Date", "Cloth used", "What went well", "Better next time"],
                   rows, [2, 1.2, 1.6, 3, 3], row_h=13 * mm)]


def ws_quality(st):
    return ws_title(st, "Garment Quality Inspection Checklist",
                    "Fill before every delivery. Fix anything marked 'No' first.") + [
        fields_line(st, ["Order no.:", "Garment:", "Checked on:"]), Spacer(1, 4 * mm),
        checklist(QUALITY_CHECKLIST, extra_cols=("Yes", "No"), row_h=12 * mm),
        Spacer(1, 6 * mm), blank_box(st, "Problems found and how they were fixed", 40 * mm)]


def ws_progress(st):
    rows = [[str(i + 1), s, "", ""] for i, s in enumerate(PROGRESS_SKILLS)]
    return ws_title(st, "Learning Progress Tracker",
                    "Tick when you can do the skill without looking at the book.") + [
        form_table(["No.", "I can...", "Date", "Tick"], rows, [0.6, 6.4, 1.6, 0.9],
                   row_h=8.2 * mm)]


def ws_rate_card(st):
    rows = [[i, "", "", ""] for i in RATE_ITEMS]
    return ws_title(st, "My Rate Card",
                    "Ask two or three tailors near you, then write your own prices.") + [
        form_table(["Garment", "Stitching (Rs.)", "With lining (Rs.)", "Days needed"], rows,
                   [4, 2, 2, 1.6], row_h=11 * mm)]


def ws_order_list(st):
    rows = [["" for _ in range(9)] for _ in range(24)]
    return ws_title(st, "Order List", "One line per order. Use the same number on the order "
                                      "sheet and the cloth bag.") + [
        fields_line(st, ["Month / year:"]), Spacer(1, 3 * mm),
        form_table(["No.", "Customer", "Garment", "Ordered", "Trial", "Due", "Price", "Paid",
                    "Done"], rows, [0.8, 2.6, 2, 1.3, 1.3, 1.3, 1.2, 1.2, 0.9],
                   row_h=8.4 * mm)]


def _customer_card(st, title, items):
    rows = [[str(i + 1), m, "", "", ""] for i, m in enumerate(items)]
    row_h = 6.9 * mm if len(items) > 22 else 8 * mm
    return ws_title(st, title, "Numbers match Chapter 7. Measure again every few months.") + [
        fields_line(st, ["Customer no.:", "Name:", "Mobile:"]),
        fields_line(st, ["Area:", "Fit liked: tight / normal / loose"]), Spacer(1, 3 * mm),
        form_table(["No.", "Measurement (inches)", "Date:", "Date:", "Date:"], rows,
                   [0.6, 5, 1.6, 1.6, 1.6], row_h=row_h),
        Spacer(1, 3 * mm), blank_box(st, "Notes (body shape, likes, dislikes)", 18 * mm)]


def ws_customer_ladies(st):
    return _customer_card(st, "Customer Card: Ladies", MEASURE_LADIES)


def ws_customer_gents(st):
    return _customer_card(st, "Customer Card: Gents", MEASURE_GENTS)


def ws_order_sheet(st):
    garments = "Blouse · Kurta/Kameez · Salwar · Churidar · Pant/Pyjama · Petticoat · " \
               "Lehenga · Frock · Shirt · Other: ______"
    meas = [["Full length", "", "Shoulder to bust point", ""], ["Shoulder", "", "Blouse length", ""],
            ["Bust / chest", "", "Neck / collar round", ""], ["Upper chest", "", "Bottom length", ""],
            ["Waist", "", "Bottom waist", ""], ["Hip (seat)", "", "Thigh round", ""],
            ["Armhole round", "", "Knee round", ""], ["Sleeve length", "", "Calf round", ""],
            ["Sleeve round", "", "Bottom opening (mohri)", ""],
            ["Front neck depth", "", "Slit length", ""], ["Back neck depth", "", "Other", ""]]
    cloth = [["Customer's cloth / shop cloth", ""], ["Cloth type and colour", ""],
             ["Length received (m)", ""], ["Lining", ""], ["Extra pieces given", ""]]
    design = [["Lining", "Piping", "Dori / latkan", "Pads"], ["Zip", "Hooks", "Buttons", "Pocket"],
              ["Pico / fall", "Interlock", "Embroidery", "Elastic"]]
    design = [[f"☐ {x}" for x in r] for r in design]
    charges = [["Stitching", "", "Measured", "☐"], ["Lining / material", "", "Cloth cut", "☐"],
               ["Extras", "", "Trial done", "☐"], ["Total", "", "Stitched", "☐"],
               ["Advance paid", "", "Finished and pressed", "☐"],
               ["Balance", "", "Delivered / fully paid", "☐"]]
    return ws_title(st, "Order Sheet", "Fill in front of the customer. Pin a small piece of "
                                       "the cloth in the box.") + [
        fields_line(st, ["Order no.:", "Customer:", "Mobile:"]),
        fields_line(st, ["Order date:", "Trial date:", "Delivery date:"]), Spacer(1, 2 * mm),
        Paragraph(f"<b>Garment:</b> {garments}", st["cell"]), Spacer(1, 2 * mm),
        form_table(["Measurement", "in", "Measurement", "in"], meas, [3, 1, 3, 1],
                   row_h=5.8 * mm),
        Spacer(1, 2 * mm),
        form_table(["Cloth", "Details"], cloth, [3, 5], row_h=5.8 * mm),
        Spacer(1, 2 * mm),
        form_table(["Design options", "", "", ""], design, [1, 1, 1, 1], row_h=6.2 * mm,
                   zebra=False),
        Spacer(1, 2 * mm),
        form_table(["Charges (Rs.)", "", "Work done", ""], charges, [3, 2, 3, 1],
                   row_h=6.2 * mm),
        Spacer(1, 2 * mm), blank_box(st, "Neck design / special notes / cloth sample", 28 * mm)]


def ws_tech_drawing(st):
    from reportlab.platypus import Flowable

    class Croquis(Flowable):
        """5 mm grid with plain front and back outline figures to sketch over."""

        def wrap(self, aw, ah):
            self.w, self.h = S.FRAME_W, 150 * mm
            return self.w, self.h

        def draw(self):
            c = self.canv
            c.setStrokeColor(S.SAND_DARK)
            c.setLineWidth(0.3)
            step = 5 * mm
            x = 0
            while x <= self.w + 0.1:
                c.line(x, 0, x, self.h)
                x += step
            y = 0
            while y <= self.h + 0.1:
                c.line(0, y, self.w, y)
                y += step
            c.setStrokeColor(S.MUTED)
            c.setLineWidth(0.8)
            for cx, lab in ((self.w * 0.28, "FRONT"), (self.w * 0.72, "BACK")):
                top = self.h - 18 * mm
                c.circle(cx, top + 8 * mm, 7 * mm)
                p = c.beginPath()
                p.moveTo(cx - 2 * mm, top + mm)
                for dx, dy in [(-20, -4), (-24, -40), (-18, -70), (-22, -120),
                               (-6, -120), (0, -70), (6, -120), (22, -120), (18, -70),
                               (24, -40), (20, -4), (2, 1)]:
                    p.lineTo(cx + dx * mm, top + dy * mm)
                c.drawPath(p, stroke=1, fill=0)
                text(c, cx - 30 * mm, self.h - 5 * mm, lab, size=8, color=S.MUTED, bold=True)

    return ws_title(st, "Technical Drawing", "Sketch the garment over the figures. "
                                             "Grid = 5 mm.") + [
        fields_line(st, ["Order no.:", "Customer:"]), Spacer(1, 2 * mm), Croquis(),
        Spacer(1, 3 * mm), blank_box(st, "Construction notes and changes after the trial",
                                     40 * mm)]


def ws_notes(st):
    rows = [[""] for _ in range(26)]
    return ws_title(st, "Notes") + [form_table([""], rows, [1], row_h=8.6 * mm, zebra=False,
                                               header_row=False)]


REGISTRY = {
    "personal": ws_personal, "cloth_calc": ws_cloth_calc,
    "cutting_checklist": ws_cutting_checklist, "paper_drill": ws_paper_drill,
    "stitch_tracker": ws_stitch_tracker, "project_record": ws_project_record,
    "quality": ws_quality, "progress": ws_progress, "rate_card": ws_rate_card,
    "order_list": ws_order_list, "customer_ladies": ws_customer_ladies,
    "customer_gents": ws_customer_gents, "order_sheet": ws_order_sheet,
    "tech_drawing": ws_tech_drawing, "notes": ws_notes,
}


def make_worksheet(name, st):
    """A worksheet is kept on one page: it moves to a new page if it does not fit."""
    return [KeepTogether(REGISTRY[name](st))]

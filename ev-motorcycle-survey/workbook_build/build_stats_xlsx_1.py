import json
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

with open('work/recoded_data.json') as f:
    rows = json.load(f)

N = len(rows)  # 25

wb = openpyxl.Workbook()

INDIGO = "241C4E"
CORAL = "E8543E"
LAVENDER = "EFECF7"
WHITE = "FFFFFF"

FONT = "Calibri"
hdr_font = Font(name=FONT, bold=True, color=WHITE, size=11)
hdr_fill = PatternFill("solid", fgColor=INDIGO)
title_font = Font(name=FONT, bold=True, color=INDIGO, size=13)
sub_font = Font(name=FONT, bold=True, color=CORAL, size=11)
note_font = Font(name=FONT, italic=True, color="5A5468", size=10)
bold = Font(name=FONT, bold=True)
normal = Font(name=FONT, size=11)
thin = Side(style="thin", color="D8D2E8")
border = Border(left=thin, right=thin, top=thin, bottom=thin)
band_fill = PatternFill("solid", fgColor=LAVENDER)

def style_header_row(ws, row, col_start, col_end):
    for c in range(col_start, col_end + 1):
        cell = ws.cell(row=row, column=c)
        cell.font = hdr_font
        cell.fill = hdr_fill
        cell.border = border
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

def style_data_cell(ws, row, col, band=False):
    cell = ws.cell(row=row, column=col)
    cell.font = normal
    cell.border = border
    if band:
        cell.fill = band_fill
    return cell

def title(ws, cell_ref, text):
    ws[cell_ref] = text
    ws[cell_ref].font = title_font

def subtitle(ws, cell_ref, text):
    ws[cell_ref] = text
    ws[cell_ref].font = sub_font

def note(ws, cell_ref, text):
    ws[cell_ref] = text
    ws[cell_ref].font = note_font

def autofit(ws, widths):
    for col, w in widths.items():
        ws.column_dimensions[col].width = w

# =====================================================================
# SHEET 0: READ ME
# =====================================================================
ws = wb.active
ws.title = "Read Me"
title(ws, "A1", "Statistical Analysis — Electric Motorcycles in Delhi NCR")
ws["A2"] = "Companion workbook to the Business Research Report. Built to mirror the technique and presentation format of the course reference workbook: observed/expected tables for chi-square, hypothesis stated as H0/H1, critical value named at a specific confidence level, explicit accept/reject decision."
ws["A2"].font = normal
ws["A2"].alignment = Alignment(wrap_text=True)
ws.merge_cells("A2:H2")
ws.row_dimensions[2].height = 55

rows_readme = [
    ("Data", "Cleaned, recoded respondent-level data (n=25) underlying every test in this workbook. Recodes only; no test results live here."),
    ("Chi-Square", "Two tests of independence: subsidy awareness × price sensitivity, and age × purchase channel. Observed, expected and cell-contribution tables, tested at 95% confidence."),
    ("t-Test", "One-sample t-tests of the three attitudinal statements against the neutral midpoint (μ=3) on the 5-point agreement scale."),
    ("Correlation", "Pearson correlation matrix across five ordinal variables, each pair tested for significance at 95% confidence, with a thematic read of which variables move together."),
    ("ANOVA", "One-way ANOVA testing whether mean willingness-to-pay differs across occupation groups."),
    ("Regression", "Simple linear regression of willingness-to-pay on battery-durability confidence, in the standard Regression Statistics / ANOVA / Coefficients layout."),
]
r = 5
title(ws, f"A{r}", "Sheet guide")
r += 1
style_header_row(ws, r, 1, 2)
ws.cell(row=r, column=1, value="Sheet")
ws.cell(row=r, column=2, value="What it contains")
r += 1
for name, desc in rows_readme:
    ws.cell(row=r, column=1, value=name).font = bold
    ws.cell(row=r, column=1).border = border
    c2 = ws.cell(row=r, column=2, value=desc)
    c2.font = normal
    c2.border = border
    c2.alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[r].height = 32
    r += 1

r += 1
note(ws, f"A{r}", "Caveat that applies throughout: n=25 is a non-probability convenience sample. Several expected cell counts in the chi-square tests fall below the conventional threshold of 5; results are directionally reported and flagged where this applies, consistent with the Limitations section of the main report.")
ws.merge_cells(f"A{r}:H{r}")
ws.row_dimensions[r].height = 40

autofit(ws, {"A": 16, "B": 90})

# =====================================================================
# SHEET 1: DATA
# =====================================================================
ws = wb.create_sheet("Data")
headers = [
    "RespID", "Age Group", "Age (ord 1-5)", "Occupation", "Current Two-Wheeler",
    "Max WTP Band", "WTP (ord 1-5)", "Min Range Needed", "Range (ord 1-4)",
    "Battery Durability Confidence", "Durability (ord 1-5)",
    "Range Adequate for Commute", "Range Adequacy (ord 1-5)",
    "Performance Comparable to Petrol", "Performance (ord 1-5)",
    "Reaction to 10% Price Increase", "Price-Sensitive (1/0)",
    "BaaS Reaction", "BaaS-Positive (1/0)",
    "Subsidy Awareness", "Subsidy-Aware (1/0)",
    "Purchase Channel Preference", "Prefers Showroom (1/0)",
]
for i, h in enumerate(headers, start=1):
    ws.cell(row=1, column=i, value=h)
style_header_row(ws, 1, 1, len(headers))
ws.row_dimensions[1].height = 44

field_order = [
    "id","age_grp","age_ord","occupation","current_2w",
    "wtp_band","wtp_ord","range_band","range_ord",
    "durability_band","durability_ord","range_adeq_band","range_adeq_ord",
    "perf_band","perf_ord",
    "price_reaction","price_sensitive","baas_reaction","baas_positive",
    "subsidy_reaction","subsidy_aware","channel_reaction","channel_showroom",
]
for ridx, rec in enumerate(rows, start=2):
    band = (ridx % 2 == 0)
    for cidx, key in enumerate(field_order, start=1):
        cell = ws.cell(row=ridx, column=cidx, value=rec[key])
        cell.font = normal
        cell.border = border
        if band:
            cell.fill = band_fill
        if cidx == 1:
            cell.alignment = Alignment(horizontal="center")

DATA_LAST_ROW = 1 + N  # 26
autofit(ws, {get_column_letter(i): w for i, w in zip(
    range(1, len(headers) + 1),
    [8, 12, 12, 20, 18, 16, 12, 16, 12, 22, 14, 22, 14, 24, 14, 26, 14, 22, 12, 18, 12, 22, 14]
)})
ws.freeze_panes = "A2"

wb.save('work/report/stats_workbook_partial1.xlsx')
print("Part 1 (Read Me + Data) written. Rows:", N, "Data occupies rows 2 to", DATA_LAST_ROW)

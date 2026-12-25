import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

wb = openpyxl.load_workbook('work/report/stats_workbook_partial3.xlsx')

INDIGO = "241C4E"; CORAL = "E8543E"; WHITE = "FFFFFF"; FONT = "Calibri"
hdr_font = Font(name=FONT, bold=True, color=WHITE, size=11)
hdr_fill = PatternFill("solid", fgColor=INDIGO)
title_font = Font(name=FONT, bold=True, color=INDIGO, size=13)
note_font = Font(name=FONT, italic=True, color="5A5468", size=10)
bold = Font(name=FONT, bold=True)
normal = Font(name=FONT, size=11)
thin = Side(style="thin", color="D8D2E8")
border = Border(left=thin, right=thin, top=thin, bottom=thin)
result_fill = PatternFill("solid", fgColor="FFF3E0")

def title(ws, ref, text):
    ws[ref] = text; ws[ref].font = title_font
def note(ws, ref, text):
    ws[ref] = text; ws[ref].font = note_font
def labeled(ws, ref, text, b=False):
    ws[ref] = text; ws[ref].font = bold if b else normal
def num(ws, ref, formula, fmt=None, highlight=False):
    ws[ref] = formula
    ws[ref].font = bold if highlight else normal
    ws[ref].border = border
    if highlight: ws[ref].fill = result_fill
    if fmt: ws[ref].number_format = fmt
def box(ws, ref):
    ws[ref].border = border
def style_header_row(ws, row, c1, c2):
    for c in range(c1, c2 + 1):
        cell = ws.cell(row=row, column=c)
        cell.font = hdr_font; cell.fill = hdr_fill; cell.border = border
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

ws = wb.create_sheet("One-Sample t-Test")
title(ws, "A1", "One-sample t-tests against the neutral midpoint (μ = 3 on a 5-point agreement scale)")
note(ws, "A2", "H0: population mean = 3 (neutral).  H1: population mean ≠ 3.  Tested at 95% confidence, two-tailed.")
ws.merge_cells("A2:H2")

blocks = [
    ("Performance is comparable to petrol", "O"),
    ("Range available today is adequate for daily commute", "M"),
    ("Confident about battery durability over 4–5 years", "K"),
]

headers = ["Statement", "n", "Mean", "Std. Dev.", "Calculated t", "df", "Critical t (95%)", "Decision"]
r = 4
for i, h in enumerate(headers, start=1):
    ws.cell(row=r, column=i, value=h)
style_header_row(ws, r, 1, len(headers))
ws.row_dimensions[r].height = 30

r += 1
for stmt, col in blocks:
    rng = f"Data!${col}$2:${col}$26"
    labeled(ws, f"A{r}", stmt); box(ws, f"A{r}")
    ws.cell(row=r, column=1).alignment = Alignment(wrap_text=True)
    num(ws, f"B{r}", f"=COUNT({rng})")
    num(ws, f"C{r}", f"=AVERAGE({rng})", "0.000")
    num(ws, f"D{r}", f"=STDEV({rng})", "0.000")
    num(ws, f"E{r}", f"=(C{r}-3)/(D{r}/SQRT(B{r}))", "0.000", highlight=True)
    num(ws, f"F{r}", f"=B{r}-1")
    num(ws, f"G{r}", f"=TINV(0.05,F{r})", "0.000", highlight=True)
    num(ws, f"H{r}", f'=IF(ABS(E{r})>G{r},"Reject H0 (significant)","Fail to reject H0")', highlight=True)
    ws.row_dimensions[r].height = 34
    r += 1

r += 1
note(ws, f"A{r}", "Reading the result: performance and durability both clear the 95% bar (H0 rejected in each case), meaning the sample mean is genuinely different from neutral, not just numerically different by chance. Range adequacy does not clear it, so the population view on range cannot be confidently called either adequate or inadequate from this sample.")
ws.merge_cells(f"A{r}:H{r}")
ws.row_dimensions[r].height = 44

for col, w in zip("ABCDEFGH", [42, 8, 10, 11, 13, 8, 15, 26]):
    ws.column_dimensions[col].width = w

wb.save('work/report/stats_workbook_partial4.xlsx')
print("One-Sample t-Test sheet written.")

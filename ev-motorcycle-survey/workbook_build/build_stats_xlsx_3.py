import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

wb = openpyxl.load_workbook('work/report/stats_workbook_partial2.xlsx')

INDIGO = "241C4E"; CORAL = "E8543E"; LAVENDER = "EFECF7"; WHITE = "FFFFFF"; FONT = "Calibri"
hdr_font = Font(name=FONT, bold=True, color=WHITE, size=11)
hdr_fill = PatternFill("solid", fgColor=INDIGO)
title_font = Font(name=FONT, bold=True, color=INDIGO, size=13)
sub_font = Font(name=FONT, bold=True, color=CORAL, size=11)
note_font = Font(name=FONT, italic=True, color="5A5468", size=10)
bold = Font(name=FONT, bold=True)
normal = Font(name=FONT, size=11)
thin = Side(style="thin", color="D8D2E8")
border = Border(left=thin, right=thin, top=thin, bottom=thin)
result_fill = PatternFill("solid", fgColor="FFF3E0")

def title(ws, ref, text):
    ws[ref] = text; ws[ref].font = title_font
def subtitle(ws, ref, text):
    ws[ref] = text; ws[ref].font = sub_font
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

# =====================================================================
# SHEET: TWO-SAMPLE t-TEST
# =====================================================================
ws = wb.create_sheet("Two-Sample t-Test")
title(ws, "A1", "Independent two-sample t-test (equal variances assumed)")
labeled(ws, "A2", "Battery-durability confidence: price-sensitive respondents vs. price-tolerant respondents")
labeled(ws, "A3", "H0: μ(sensitive) = μ(tolerant)  —  no difference in mean durability confidence between the two groups.")
labeled(ws, "A4", "H1: μ(sensitive) ≠ μ(tolerant)  —  the two groups genuinely differ in mean durability confidence.")
note(ws, "A5", "Groups: 'Price-sensitive' = would switch to a cheaper brand or back to petrol on a 10% price rise; 'Price-tolerant' = would delay the purchase or still buy regardless (Data column Q).")
ws.merge_cells("A5:H5")
ws.row_dimensions[5].height = 30

headers = ["", "Price-sensitive", "Price-tolerant"]
r = 7
for i, h in enumerate(headers):
    ws.cell(row=r, column=1 + i, value=h)
style_header_row(ws, r, 1, 3)

labeled(ws, f"A{r+1}", "n (Observations)", b=True); box(ws, f"A{r+1}")
num(ws, f"B{r+1}", "=COUNTIFS(Data!$Q$2:$Q$26,1)")
num(ws, f"C{r+1}", "=COUNTIFS(Data!$Q$2:$Q$26,0)")

labeled(ws, f"A{r+2}", "Mean", b=True); box(ws, f"A{r+2}")
num(ws, f"B{r+2}", "=AVERAGEIF(Data!$Q$2:$Q$26,1,Data!$K$2:$K$26)", "0.000")
num(ws, f"C{r+2}", "=AVERAGEIF(Data!$Q$2:$Q$26,0,Data!$K$2:$K$26)", "0.000")

labeled(ws, f"A{r+3}", "Variance (sample)", b=True); box(ws, f"A{r+3}")
num(ws, f"B{r+3}", f"=SUMPRODUCT((Data!$Q$2:$Q$26=1)*(Data!$K$2:$K$26-B{r+2})^2)/(B{r+1}-1)", "0.000")
num(ws, f"C{r+3}", f"=SUMPRODUCT((Data!$Q$2:$Q$26=0)*(Data!$K$2:$K$26-C{r+2})^2)/(C{r+1}-1)", "0.000")

r2 = r + 5
labeled(ws, f"A{r2}", "Pooled variance", b=True)
num(ws, f"B{r2}", f"=((B{r+1}-1)*B{r+3}+(C{r+1}-1)*C{r+3})/(B{r+1}+C{r+1}-2)", "0.000")
labeled(ws, f"A{r2+1}", "Hypothesized mean difference", b=True)
num(ws, f"B{r2+1}", "=0")
labeled(ws, f"A{r2+2}", "df", b=True)
num(ws, f"B{r2+2}", f"=B{r+1}+C{r+1}-2")
labeled(ws, f"A{r2+3}", "t Stat (calculated)", b=True)
num(ws, f"B{r2+3}", f"=(B{r+2}-C{r+2})/SQRT(B{r2}*(1/B{r+1}+1/C{r+1}))", "0.000", highlight=True)
labeled(ws, f"A{r2+4}", "P(T<=t) one-tail", b=True)
num(ws, f"B{r2+4}", f"=TDIST(ABS(B{r2+3}),B{r2+2},1)", "0.0000")
labeled(ws, f"A{r2+5}", "t Critical one-tail (95%)", b=True)
num(ws, f"B{r2+5}", f"=TINV(0.10,B{r2+2})", "0.000")
labeled(ws, f"A{r2+6}", "P(T<=t) two-tail", b=True)
num(ws, f"B{r2+6}", f"=TDIST(ABS(B{r2+3}),B{r2+2},2)", "0.0000", highlight=True)
labeled(ws, f"A{r2+7}", "t Critical two-tail (95%)", b=True)
num(ws, f"B{r2+7}", f"=TINV(0.05,B{r2+2})", "0.000", highlight=True)
labeled(ws, f"A{r2+8}", "Decision", b=True)
num(ws, f"B{r2+8}", f'=IF(ABS(B{r2+3})>B{r2+7},"Reject H0: groups genuinely differ","Fail to reject H0")', highlight=True)

rN = r2 + 10
note(ws, f"A{rN}", "H0: durability confidence of price-sensitive respondents = durability confidence of price-tolerant respondents.")
note(ws, f"A{rN+1}", "H1: durability confidence differs between the two groups.")
note(ws, f"A{rN+2}", "Reading the result: price-sensitive respondents rate durability confidence far lower than price-tolerant respondents. This is the strongest single result in the workbook, and it reframes the report's price-sensitivity finding: what looks like a price objection is, for this group, substantially a durability-trust objection wearing a price label.")
ws.merge_cells(f"A{rN+2}:H{rN+2}")
ws.row_dimensions[rN+2].height = 44

for col, w in zip("ABCDEFGH", [30, 18, 18, 10, 10, 10, 10, 10]):
    ws.column_dimensions[col].width = w

wb.save('work/report/stats_workbook_partial3.xlsx')
print("Two-Sample t-Test sheet written. r2 block starts row", r2)

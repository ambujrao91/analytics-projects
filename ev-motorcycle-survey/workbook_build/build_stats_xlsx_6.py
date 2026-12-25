import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

wb = openpyxl.load_workbook('work/report/stats_workbook_partial5.xlsx')

INDIGO = "241C4E"; CORAL = "E8543E"; WHITE = "FFFFFF"; FONT = "Calibri"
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

ws = wb.create_sheet("ANOVA")
title(ws, "A1", "One-way ANOVA (Single Factor): willingness-to-pay band by occupation")
labeled(ws, "A2", "H0: μ(Salaried private) = μ(Self-employed) = μ(Student) = μ(Salaried public)  —  WTP does not differ by occupation.")
labeled(ws, "A3", "H1: at least one occupation group's mean WTP differs from the others.")
ws.merge_cells("A2:H2"); ws.merge_cells("A3:H3")

occ_labels = ["Salaried — private sector", "Self-employed / business", "Student", "Salaried — public sector"]

subtitle(ws, "A5", "Group summary")
headers = ["Occupation", "Count", "Sum", "Average", "Variance"]
r = 6
for i, h in enumerate(headers, start=1):
    ws.cell(row=r, column=i, value=h)
style_header_row(ws, r, 1, len(headers))

r += 1
first_group_row = r
for lab in occ_labels:
    labeled(ws, f"A{r}", lab); box(ws, f"A{r}")
    num(ws, f"B{r}", f'=COUNTIF(Data!$D$2:$D$26,A{r})')
    num(ws, f"C{r}", f'=SUMIF(Data!$D$2:$D$26,A{r},Data!$G$2:$G$26)')
    num(ws, f"D{r}", f"=C{r}/B{r}", "0.000")
    num(ws, f"E{r}", f'=SUMPRODUCT((Data!$D$2:$D$26=A{r})*(Data!$G$2:$G$26-D{r})^2)/(B{r}-1)', "0.000")
    r += 1
last_group_row = r - 1

r += 1
labeled(ws, f"A{r}", "Grand mean", b=True)
num(ws, f"B{r}", f"=AVERAGE(Data!$G$2:$G$26)", "0.000")
grand_mean_row = r
labeled(ws, f"A{r+1}", "N (total)", b=True)
num(ws, f"B{r+1}", f"=SUM(B{first_group_row}:B{last_group_row})")
n_total_row = r + 1
labeled(ws, f"A{r+2}", "k (groups)", b=True)
num(ws, f"B{r+2}", f"={len(occ_labels)}")
k_row = r + 2

r += 4
subtitle(ws, f"A{r}", "ANOVA")
r += 1
headers2 = ["Source of Variation", "SS", "df", "MS", "F", "P-value", "F crit"]
for i, h in enumerate(headers2, start=1):
    ws.cell(row=r, column=i, value=h)
style_header_row(ws, r, 1, len(headers2))
r += 1

between_row = r
labeled(ws, f"A{r}", "Between Groups")
ss_between = "+".join([f"B{gr}*(D{gr}-$B${grand_mean_row})^2" for gr in range(first_group_row, last_group_row + 1)])
num(ws, f"B{r}", f"={ss_between}", "0.000")
num(ws, f"C{r}", f"=$B${k_row}-1")
num(ws, f"D{r}", f"=B{r}/C{r}", "0.000")

r += 1
within_row = r
labeled(ws, f"A{r}", "Within Groups")
ss_within = "+".join([f"SUMPRODUCT((Data!$D$2:$D$26=A{gr})*(Data!$G$2:$G$26-D{gr})^2)" for gr in range(first_group_row, last_group_row + 1)])
num(ws, f"B{r}", f"={ss_within}", "0.000")
num(ws, f"C{r}", f"=$B${n_total_row}-$B${k_row}")
num(ws, f"D{r}", f"=B{r}/C{r}", "0.000")

num(ws, f"E{between_row}", f"=D{between_row}/D{within_row}", "0.000", highlight=True)
num(ws, f"F{between_row}", f"=FDIST(E{between_row},C{between_row},C{within_row})", "0.0000", highlight=True)
num(ws, f"G{between_row}", f"=FINV(0.05,C{between_row},C{within_row})", "0.000", highlight=True)

r += 1
labeled(ws, f"A{r}", "Total")
num(ws, f"B{r}", f"=B{between_row}+B{within_row}", "0.000")
num(ws, f"C{r}", f"=C{between_row}+C{within_row}")
total_row = r

r += 2
labeled(ws, f"A{r}", "Decision", b=True)
num(ws, f"B{r}", f'=IF(E{between_row}>G{between_row},"Reject H0: WTP differs significantly by occupation","Fail to reject H0")', highlight=True)
ws.merge_cells(f"B{r}:E{r}")

r += 2
note(ws, f"A{r}", "Group means (WTP ord, 1=lowest band to 5=highest): Self-employed 3.29 and Salaried-private 3.00 sit well above Student 1.00 and Salaried-public 2.00. Read alongside the correlation sheet's finding that age does not predict WTP, this points to economic segment specifically, not age or life stage, as what actually drives price tolerance.")
ws.merge_cells(f"A{r}:H{r}")
ws.row_dimensions[r].height = 44
r += 1
note(ws, f"A{r}", "Caveat: the Student and Salaried-public sector groups have only 3 respondents each; treat this result as suggestive rather than conclusive given how thin those two cells are.")
ws.merge_cells(f"A{r}:H{r}")
ws.row_dimensions[r].height = 28

for col, w in zip("ABCDEFGH", [26, 13, 13, 11, 11, 11, 11, 10]):
    ws.column_dimensions[col].width = w

wb.save('work/report/stats_workbook_partial6.xlsx')
print("ANOVA sheet written. between_row", between_row, "within_row", within_row)

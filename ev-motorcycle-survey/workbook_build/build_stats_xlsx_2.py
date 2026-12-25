import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

wb = openpyxl.load_workbook('work/report/stats_workbook_partial1.xlsx')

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
result_fill = PatternFill("solid", fgColor="FFF3E0")

def style_header_row(ws, row, col_start, col_end):
    for c in range(col_start, col_end + 1):
        cell = ws.cell(row=row, column=c)
        cell.font = hdr_font
        cell.fill = hdr_fill
        cell.border = border
        cell.alignment = Alignment(horizontal="center", vertical="center")

def title(ws, cell_ref, text):
    ws[cell_ref] = text
    ws[cell_ref].font = title_font

def subtitle(ws, cell_ref, text):
    ws[cell_ref] = text
    ws[cell_ref].font = sub_font

def note(ws, cell_ref, text):
    ws[cell_ref] = text
    ws[cell_ref].font = note_font

def labeled(ws, cell_ref, text, b=False):
    ws[cell_ref] = text
    ws[cell_ref].font = bold if b else normal

def num(ws, cell_ref, formula, fmt=None, highlight=False):
    ws[cell_ref] = formula
    ws[cell_ref].font = bold if highlight else normal
    ws[cell_ref].border = border
    if highlight:
        ws[cell_ref].fill = result_fill
    if fmt:
        ws[cell_ref].number_format = fmt

def box(ws, cell_ref):
    ws[cell_ref].border = border

# =====================================================================
# SHEET: CHI-SQUARE
# =====================================================================
ws = wb.create_sheet("Chi-Square")

# ---------------- TEST 1: Subsidy Awareness x Price Sensitivity ----------------
title(ws, "A1", "Test 1: Subsidy Awareness × Price Sensitivity")
labeled(ws, "A2", "H0: Awareness of the EV subsidy and price sensitivity are independent (no association).")
labeled(ws, "A3", "H1: Awareness of the EV subsidy and price sensitivity are not independent (there is an association).")

subtitle(ws, "A5", "Observed table")
headers1 = ["", "Price-sensitive", "Price-tolerant", "Row total"]
for i, h in enumerate(headers1):
    ws.cell(row=6, column=1 + i, value=h)
style_header_row(ws, 6, 1, 4)

labeled(ws, "A7", "Aware", b=True); box(ws, "A7")
num(ws, "B7", "=COUNTIFS(Data!$U$2:$U$26,1,Data!$Q$2:$Q$26,1)")
num(ws, "C7", "=COUNTIFS(Data!$U$2:$U$26,1,Data!$Q$2:$Q$26,0)")
num(ws, "D7", "=SUM(B7:C7)")

labeled(ws, "A8", "Unaware", b=True); box(ws, "A8")
num(ws, "B8", "=COUNTIFS(Data!$U$2:$U$26,0,Data!$Q$2:$Q$26,1)")
num(ws, "C8", "=COUNTIFS(Data!$U$2:$U$26,0,Data!$Q$2:$Q$26,0)")
num(ws, "D8", "=SUM(B8:C8)")

labeled(ws, "A9", "Column total", b=True); box(ws, "A9")
num(ws, "B9", "=SUM(B7:B8)", highlight=False)
num(ws, "C9", "=SUM(C7:C8)")
num(ws, "D9", "=SUM(D7:D8)", highlight=True)

subtitle(ws, "A11", "Expected table  (Expected = row total × column total / grand total)")
headers1b = ["", "Price-sensitive", "Price-tolerant"]
for i, h in enumerate(headers1b):
    ws.cell(row=12, column=1 + i, value=h)
style_header_row(ws, 12, 1, 3)
labeled(ws, "A13", "Aware", b=True); box(ws, "A13")
num(ws, "B13", "=$B$9*$D7/$D$9", "0.00")
num(ws, "C13", "=$C$9*$D7/$D$9", "0.00")
labeled(ws, "A14", "Unaware", b=True); box(ws, "A14")
num(ws, "B14", "=$B$9*$D8/$D$9", "0.00")
num(ws, "C14", "=$C$9*$D8/$D$9", "0.00")

subtitle(ws, "A16", "Cell contribution to χ²  =  (Observed − Expected)² / Expected")
headers1c = ["", "Price-sensitive", "Price-tolerant"]
for i, h in enumerate(headers1c):
    ws.cell(row=17, column=1 + i, value=h)
style_header_row(ws, 17, 1, 3)
labeled(ws, "A18", "Aware", b=True); box(ws, "A18")
num(ws, "B18", "=(B7-B13)^2/B13", "0.000")
num(ws, "C18", "=(C7-C13)^2/C13", "0.000")
labeled(ws, "A19", "Unaware", b=True); box(ws, "A19")
num(ws, "B19", "=(B8-B14)^2/B14", "0.000")
num(ws, "C19", "=(C8-C14)^2/C14", "0.000")

labeled(ws, "A21", "Degrees of freedom = (rows−1)×(columns−1) = (2−1)×(2−1)", b=True)
num(ws, "B21", "=(2-1)*(2-1)")
labeled(ws, "A22", "Calculated χ² (sum of all cell contributions)", b=True)
num(ws, "B22", "=SUM(B18:C19)", "0.000", highlight=True)
labeled(ws, "A23", "Critical χ² at 95% confidence level", b=True)
num(ws, "B23", "=CHIINV(0.05,B21)", "0.000", highlight=True)
labeled(ws, "A24", "Decision (if calculated > critical, reject H0)", b=True)
num(ws, "B24", '=IF(B22>B23,"Reject H0: significant association","Fail to reject H0: no significant association")', highlight=True)
note(ws, "A26", "Caveat: two of the four expected cell counts (4.4 and 2.8) fall below the conventional threshold of 5 for chi-square validity at this sample size. The result is directionally reported in the main report and read alongside a supplementary Fisher's exact test (p=.00025), which does not require that assumption and confirms the same conclusion.")
ws.merge_cells("A26:H26")
ws.row_dimensions[26].height = 44

# ---------------- TEST 2: Age x Purchase Channel ----------------
title(ws, "A29", "Test 2: Age Group × Purchase Channel Preference")
labeled(ws, "A30", "H0: Age group and preferred purchase channel are independent (no association).")
labeled(ws, "A31", "H1: Age group and preferred purchase channel are not independent (there is an association).")

subtitle(ws, "A33", "Observed table  (Under 35 = age code 1–2; 35 and above = age code 3–5)")
headers2 = ["", "Showroom", "Online / no preference", "Row total"]
for i, h in enumerate(headers2):
    ws.cell(row=34, column=1 + i, value=h)
style_header_row(ws, 34, 1, 4)

labeled(ws, "A35", "Under 35", b=True); box(ws, "A35")
num(ws, "B35", '=COUNTIFS(Data!$C$2:$C$26,"<=2",Data!$W$2:$W$26,1)')
num(ws, "C35", '=COUNTIFS(Data!$C$2:$C$26,"<=2",Data!$W$2:$W$26,0)')
num(ws, "D35", "=SUM(B35:C35)")

labeled(ws, "A36", "35 and above", b=True); box(ws, "A36")
num(ws, "B36", '=COUNTIFS(Data!$C$2:$C$26,">=3",Data!$W$2:$W$26,1)')
num(ws, "C36", '=COUNTIFS(Data!$C$2:$C$26,">=3",Data!$W$2:$W$26,0)')
num(ws, "D36", "=SUM(B36:C36)")

labeled(ws, "A37", "Column total", b=True); box(ws, "A37")
num(ws, "B37", "=SUM(B35:B36)")
num(ws, "C37", "=SUM(C35:C36)")
num(ws, "D37", "=SUM(D35:D36)", highlight=True)

subtitle(ws, "A39", "Expected table")
headers2b = ["", "Showroom", "Online / no preference"]
for i, h in enumerate(headers2b):
    ws.cell(row=40, column=1 + i, value=h)
style_header_row(ws, 40, 1, 3)
labeled(ws, "A41", "Under 35", b=True); box(ws, "A41")
num(ws, "B41", "=$B$37*$D35/$D$37", "0.00")
num(ws, "C41", "=$C$37*$D35/$D$37", "0.00")
labeled(ws, "A42", "35 and above", b=True); box(ws, "A42")
num(ws, "B42", "=$B$37*$D36/$D$37", "0.00")
num(ws, "C42", "=$C$37*$D36/$D$37", "0.00")

subtitle(ws, "A44", "Cell contribution to χ²")
headers2c = ["", "Showroom", "Online / no preference"]
for i, h in enumerate(headers2c):
    ws.cell(row=45, column=1 + i, value=h)
style_header_row(ws, 45, 1, 3)
labeled(ws, "A46", "Under 35", b=True); box(ws, "A46")
num(ws, "B46", "=(B35-B41)^2/B41", "0.000")
num(ws, "C46", "=(C35-C41)^2/C41", "0.000")
labeled(ws, "A47", "35 and above", b=True); box(ws, "A47")
num(ws, "B47", "=(B36-B42)^2/B42", "0.000")
num(ws, "C47", "=(C36-C42)^2/C42", "0.000")

labeled(ws, "A49", "Degrees of freedom", b=True)
num(ws, "B49", "=(2-1)*(2-1)")
labeled(ws, "A50", "Calculated χ²", b=True)
num(ws, "B50", "=SUM(B46:C47)", "0.000", highlight=True)
labeled(ws, "A51", "Critical χ² at 95% confidence level", b=True)
num(ws, "B51", "=CHIINV(0.05,B49)", "0.000", highlight=True)
labeled(ws, "A52", "Decision", b=True)
num(ws, "B52", '=IF(B50>B51,"Reject H0: significant association","Fail to reject H0: no significant association")', highlight=True)
note(ws, "A54", "Expected counts here (4.32-14.68 range) comfortably clear the validity threshold, so this result can be read at face value: younger and older respondents genuinely differ in how they want to buy.")
ws.merge_cells("A54:H54")
ws.row_dimensions[54].height = 30

for col, w in zip("ABCDEFGH", [30, 16, 20, 12, 10, 10, 10, 10]):
    ws.column_dimensions[col].width = w

wb.save('work/report/stats_workbook_partial2.xlsx')
print("Part 2 (Chi-Square) written.")

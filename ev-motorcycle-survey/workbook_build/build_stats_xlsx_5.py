import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

wb = openpyxl.load_workbook('work/report/stats_workbook_partial4.xlsx')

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
diag_fill = PatternFill("solid", fgColor="D8D2E8")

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

ws = wb.create_sheet("Correlation")
title(ws, "A1", "Pearson correlation matrix (n = 25, five ordinal variables)")
note(ws, "A2", "Variables: WTP band (Data!G), minimum range needed (Data!I), battery durability confidence (Data!K), performance-comparable-to-petrol (Data!O), age group code (Data!C).")
ws.merge_cells("A2:H2")
ws.row_dimensions[2].height = 20

vars_ = [("WTP band", "G"), ("Min range needed", "I"), ("Durability conf.", "K"), ("Performance", "O"), ("Age (ord)", "C")]
r0 = 4
# header row
ws.cell(row=r0, column=1, value="")
for j, (vname, _) in enumerate(vars_, start=2):
    ws.cell(row=r0, column=j, value=vname)
style_header_row(ws, r0, 1, 1 + len(vars_))
ws.row_dimensions[r0].height = 32
# row labels + header col
for i, (vname, _) in enumerate(vars_, start=1):
    c = ws.cell(row=r0 + i, column=1, value=vname)
    c.font = hdr_font; c.fill = hdr_fill; c.border = border
    c.alignment = Alignment(vertical="center")

for i, (vni, coli) in enumerate(vars_, start=1):
    for j, (vnj, colj) in enumerate(vars_, start=1):
        cell_ref = f"{openpyxl.utils.get_column_letter(1+j)}{r0+i}"
        if i == j:
            ws[cell_ref] = 1
            ws[cell_ref].font = bold
            ws[cell_ref].fill = diag_fill
            ws[cell_ref].border = border
            ws[cell_ref].number_format = "0.000"
        elif j < i:
            num(ws, cell_ref, f"=CORREL(Data!${coli}$2:${coli}$26,Data!${colj}$2:${colj}$26)", "0.000")
        else:
            ws[cell_ref] = ""
            ws[cell_ref].border = border

r_end = r0 + len(vars_)

# --- significance testing block ---
r1 = r_end + 3
subtitle(ws, f"A{r1}", "Significance test for each pair  (t = r × √[(n−2) / (1−r²)],  n = 25, df = 23)")
labeled(ws, f"A{r1+1}", "H0: r = 0, there is no correlation.   H1: r ≠ 0, there is a significant correlation.  Critical t at 95% confidence, df=23 shown once at right.")
ws.merge_cells(f"A{r1+1}:H{r1+1}")

headers = ["Pair", "r", "Calculated t", "Critical t (95%)", "Decision"]
r2 = r1 + 3
for i, h in enumerate(headers, start=1):
    ws.cell(row=r2, column=i, value=h)
style_header_row(ws, r2, 1, len(headers))
ws.row_dimensions[r2].height = 22

pairs = []
for i in range(len(vars_)):
    for j in range(i + 1, len(vars_)):
        pairs.append((vars_[i], vars_[j]))

rr = r2 + 1
for (vni, coli), (vnj, colj) in pairs:
    r_cell = f"{openpyxl.utils.get_column_letter(1+ (vars_.index((vni,coli))+1) )}"  # not used, computed directly below
    corr_formula = f"CORREL(Data!${coli}$2:${coli}$26,Data!${colj}$2:${colj}$26)"
    labeled(ws, f"A{rr}", f"{vni}  ×  {vnj}"); box(ws, f"A{rr}")
    num(ws, f"B{rr}", f"={corr_formula}", "0.000")
    num(ws, f"C{rr}", f"=B{rr}*SQRT((25-2)/(1-B{rr}^2))", "0.000", highlight=True)
    num(ws, f"D{rr}", "=TINV(0.05,23)", "0.000")
    num(ws, f"E{rr}", f'=IF(ABS(C{rr})>D{rr},"Significant","Not significant")', highlight=True)
    rr += 1

rr += 1
subtitle(ws, f"A{rr}", "Thematic read (variables that move together, in the style of the course's segment-naming exercise)")
rr += 1
note(ws, f"A{rr}", "Confidence cluster: durability confidence and performance move together strongly (r=.86) and both drive WTP (r=.77 and .65) — this looks like one latent 'EV confidence' factor rather than two separate concerns.")
ws.merge_cells(f"A{rr}:H{rr}"); ws.row_dimensions[rr].height = 28
rr += 1
note(ws, f"A{rr}", "Life-stage cluster: age correlates with needing more range (r=.64) and with lower performance confidence (r=-.47) — older respondents are the more range-anxious, more skeptical segment, independent of price.")
ws.merge_cells(f"A{rr}:H{rr}"); ws.row_dimensions[rr].height = 28
rr += 1
note(ws, f"A{rr}", "Notably, age does NOT correlate with WTP (r=.03, not significant) — price tolerance in this sample is an economic-segment effect (see ANOVA sheet), not an age effect.")
ws.merge_cells(f"A{rr}:H{rr}"); ws.row_dimensions[rr].height = 28

for col, w in zip("ABCDEFGH", [22, 14, 14, 14, 16, 10, 10, 10]):
    ws.column_dimensions[col].width = w

wb.save('work/report/stats_workbook_partial5.xlsx')
print("Correlation sheet written. Pairs:", len(pairs))

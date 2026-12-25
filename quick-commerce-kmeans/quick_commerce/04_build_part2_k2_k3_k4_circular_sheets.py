# Quick commerce workbook, part 2: circular-reference K-means sheets for k = 2, 3, 4 with
# distance formulas, MATCH(MIN()) cluster column and IFERROR(AVERAGEIF()) centroid tables.

import openpyxl
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import pandas as pd
import json

df = pd.read_csv('sample_data.csv')
n = len(df)
numeric_cols = ['Customer_Age','Order_Value','Delivery_Time_Min','Distance_Km','Items_Count','Customer_Rating','Delivery_Partner_Rating']
init_indices = json.load(open('init_indices.json'))

FONT_NAME = 'Calibri'
HEADER_FILL = PatternFill('solid', start_color='1F4E5F', end_color='1F4E5F')
ACCENT_FILL = PatternFill('solid', start_color='DCE9EF', end_color='DCE9EF')
YELLOW_FILL = PatternFill('solid', start_color='FFF3CD', end_color='FFF3CD')
HEADER_FONT = Font(name=FONT_NAME, bold=True, color='FFFFFF', size=11)
LABEL_FONT = Font(name=FONT_NAME, bold=True, size=11)
NORMAL_FONT = Font(name=FONT_NAME, size=11)
BLUE_FONT = Font(name=FONT_NAME, size=11, color='0000FF')
CENTER = Alignment(horizontal='center', vertical='center', wrap_text=True)
LEFT = Alignment(horizontal='left', vertical='center')
THIN = Side(style='thin', color='BFBFBF')
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

wb = load_workbook('QC_workbook_partial.xlsx')

def build_k_sheet(wb, sheet_name, k):
    ws = wb.create_sheet(sheet_name)
    z_cols = [f'Z {c}' for c in numeric_cols]

    # Columns: Order_ID, 7 raw numeric, 7 Z, k Dist_C columns, Cluster
    headers = ['Order_ID'] + numeric_cols + z_cols + [f'Dist_C{c}' for c in range(1,k+1)] + ['Cluster']
    for j, h in enumerate(headers, start=1):
        c = ws.cell(row=1, column=j, value=h)
        c.font = HEADER_FONT; c.fill = HEADER_FILL; c.alignment = CENTER; c.border = BORDER

    n_num = len(numeric_cols)
    dist_start_col = 1 + 1 + n_num + n_num + 1  # 1(orderid)+numeric+z -> next col is dist start
    # recompute precisely:
    # col1=Order_ID, col2..col(1+n_num)=numeric, col(2+n_num)..col(1+2*n_num)=Z, then dist cols, then Cluster
    numeric_start = 2
    z_start = 2 + n_num
    dist_start = 2 + 2*n_num
    cluster_col = dist_start + k

    # Data rows: pull from clean_scaled sheet (Order_ID, raw, Z all already there)
    for i in range(2, n+2):
        ws.cell(row=i, column=1, value=f"='clean_scaled'!A{i}").font = NORMAL_FONT
        for kk in range(n_num):
            ws.cell(row=i, column=numeric_start+kk, value=f"='clean_scaled'!{get_column_letter(2+kk)}{i}").font = NORMAL_FONT
        for kk in range(n_num):
            ws.cell(row=i, column=z_start+kk, value=f"='clean_scaled'!{get_column_letter(2+n_num+kk)}{i}").font = NORMAL_FONT

    # ---- Centroid block placed below the data table ----
    # We'll place centroid table starting a couple rows after the data, in columns to the right is cleaner,
    # but to keep AVERAGEIF simple (needs full column ranges), place centroid table far below data in same columns.
    centroid_header_row = n + 4
    ws.cell(row=centroid_header_row, column=1, value='CENTROIDS (recalculated via AVERAGEIF on Cluster column)').font = LABEL_FONT
    centroid_col_header_row = centroid_header_row + 1
    ws.cell(row=centroid_col_header_row, column=1, value='Cluster').font = HEADER_FONT
    ws.cell(row=centroid_col_header_row, column=1).fill = HEADER_FILL
    ws.cell(row=centroid_col_header_row, column=1).alignment = CENTER
    for kk in range(n_num):
        c = ws.cell(row=centroid_col_header_row, column=2+kk, value=f'Z {numeric_cols[kk]}')
        c.font = HEADER_FONT; c.fill = HEADER_FILL; c.alignment = CENTER; c.border = BORDER
    ws.cell(row=centroid_col_header_row, column=1).border = BORDER

    z_range_rows = f"2:{n+1}"
    cluster_col_letter = get_column_letter(cluster_col)

    centroid_rows = []
    for c in range(1, k+1):
        r = centroid_col_header_row + c
        centroid_rows.append(r)
        ws.cell(row=r, column=1, value=c).font = NORMAL_FONT
        ws.cell(row=r, column=1).fill = ACCENT_FILL
        ws.cell(row=r, column=1).alignment = CENTER
        for kk in range(n_num):
            zcol_letter = get_column_letter(z_start+kk)
            formula = f"=IFERROR(AVERAGEIF(${cluster_col_letter}$2:${cluster_col_letter}${n+1},{r-centroid_col_header_row},{zcol_letter}$2:{zcol_letter}${n+1}),0)"
            ws.cell(row=r, column=2+kk, value=formula).font = NORMAL_FONT
            ws.cell(row=r, column=2+kk).fill = ACCENT_FILL

    # ---- Initial seed centroids (hardcoded, blue font, for FIRST iteration bootstrap) ----
    # These live in a separate small reference block so the AVERAGEIF-based centroid table above
    # can be manually "seeded" once, then the workbook recalculates using Excel's iterative calculation.
    seed_header_row = centroid_rows[-1] + 3
    ws.cell(row=seed_header_row, column=1, value='INITIAL SEED CENTROIDS (hardcoded, kmeans++ style draw, seed=24) - for reference only').font = LABEL_FONT
    idxs = init_indices[str(k)]
    seed_col_header_row = seed_header_row + 1
    ws.cell(row=seed_col_header_row, column=1, value='Cluster').font = HEADER_FONT
    ws.cell(row=seed_col_header_row, column=1).fill = HEADER_FILL
    for kk in range(n_num):
        c = ws.cell(row=seed_col_header_row, column=2+kk, value=f'Z {numeric_cols[kk]}')
        c.font = HEADER_FONT; c.fill = HEADER_FILL; c.alignment = CENTER; c.border = BORDER
    for c, idx in enumerate(idxs, start=1):
        r = seed_col_header_row + c
        ws.cell(row=r, column=1, value=c).font = NORMAL_FONT
        # seed centroid = Z-values of the chosen data row (idx is 0-indexed into original df -> excel row idx+2)
        src_row = idx + 2
        for kk in range(n_num):
            zcol_letter = get_column_letter(z_start+kk)
            ws.cell(row=r, column=2+kk, value=f"={zcol_letter}{src_row}").font = BLUE_FONT

    # ---- Distance formulas (Dist_C1..Dist_Ck) referencing the CENTROID table (not seed table) ----
    for i in range(2, n+2):
        for c in range(1, k+1):
            centroid_row = centroid_rows[c-1]
            terms = []
            for kk in range(n_num):
                zcol_letter = get_column_letter(z_start+kk)
                terms.append(f"({zcol_letter}{i}-${get_column_letter(2+kk)}${centroid_row})^2")
            formula = "=SQRT(" + "+".join(terms) + ")"
            ws.cell(row=i, column=dist_start+c-1, value=formula).font = NORMAL_FONT

    # ---- Cluster assignment: MATCH(MIN(dist range), dist range, 0) ----
    dist_col_letters = [get_column_letter(dist_start+c) for c in range(k)]
    for i in range(2, n+2):
        rng = f"{dist_col_letters[0]}{i}:{dist_col_letters[-1]}{i}"
        formula = f"=MATCH(MIN({rng}),{rng},0)"
        ws.cell(row=i, column=cluster_col, value=formula).font = NORMAL_FONT
        ws.cell(row=i, column=cluster_col).fill = YELLOW_FILL

    # column widths
    for j in range(1, len(headers)+1):
        ws.column_dimensions[get_column_letter(j)].width = 13
    ws.freeze_panes = 'B2'
    return ws

build_k_sheet(wb, 'K2', 2)
build_k_sheet(wb, 'K3 Final Cluster', 3)
build_k_sheet(wb, 'K4', 4)

wb.save('QC_workbook_partial2.xlsx')
print('saved K2, K3, K4 sheets')

# ---- Follow-up snippet (same turn): enable iterative calculation ----
from openpyxl import load_workbook
wb = load_workbook('QC_workbook_partial2.xlsx')
wb.calculation.iterate = True
wb.calculation.iterateCount = 100
wb.calculation.iterateDelta = 0.0001
wb.save('QC_workbook_partial2.xlsx')
print('done')

# Quick commerce workbook, part 1: raw_data, Notes and clean_scaled sheets (live AVERAGE /
# STDEV.S z-score formulas).

import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
import pandas as pd
import numpy as np

df = pd.read_csv('sample_data.csv')
n = len(df)
numeric_cols = ['Customer_Age','Order_Value','Delivery_Time_Min','Distance_Km','Items_Count','Customer_Rating','Delivery_Partner_Rating']
cat_cols = ['Company','City','Product_Category','Payment_Method','Discount_Applied']

FONT_NAME = 'Calibri'
HEADER_FILL = PatternFill('solid', start_color='1F4E5F', end_color='1F4E5F')
ACCENT_FILL = PatternFill('solid', start_color='DCE9EF', end_color='DCE9EF')
YELLOW_FILL = PatternFill('solid', start_color='FFF3CD', end_color='FFF3CD')
HEADER_FONT = Font(name=FONT_NAME, bold=True, color='FFFFFF', size=11)
LABEL_FONT = Font(name=FONT_NAME, bold=True, size=11)
NORMAL_FONT = Font(name=FONT_NAME, size=11)
BLUE_FONT = Font(name=FONT_NAME, size=11, color='0000FF')  # hardcoded inputs
TITLE_FONT = Font(name=FONT_NAME, bold=True, size=14, color='1F4E5F')
CENTER = Alignment(horizontal='center', vertical='center', wrap_text=True)
LEFT = Alignment(horizontal='left', vertical='center')
THIN = Side(style='thin', color='BFBFBF')
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

wb = Workbook()

# ================= SHEET 1: raw_data =================
ws = wb.active
ws.title = 'raw_data'
headers = df.columns.tolist()
for j, h in enumerate(headers, start=1):
    c = ws.cell(row=1, column=j, value=h)
    c.font = HEADER_FONT; c.fill = HEADER_FILL; c.alignment = CENTER; c.border = BORDER
for i, row in enumerate(df.itertuples(index=False), start=2):
    for j, val in enumerate(row, start=1):
        c = ws.cell(row=i, column=j, value=val)
        c.font = NORMAL_FONT
        c.border = BORDER
for j,h in enumerate(headers, start=1):
    ws.column_dimensions[get_column_letter(j)].width = max(12, len(h)+2)
ws.freeze_panes = 'A2'

# ================= SHEET 2: Notes =================
ws2 = wb.create_sheet('Notes')
ws2['A1'] = 'Quick Commerce Order Clustering - Workbook Notes'
ws2['A1'].font = TITLE_FONT
notes = [
    '',
    'Sample: 800 orders randomly drawn (seed = 24) from the full 9,47,752-order dataset,',
    'since a live-formula K-means with 947K rows is not feasible in Excel.',
    '',
    'Sheets:',
    '  raw_data          - the 800-order random sample as drawn',
    '  clean_scaled       - Z-scaled numeric variables (live AVERAGE/STDEV.S formulas)',
    '  K2                 - Circular-reference K-means, k=2',
    '  K3 Final Cluster    - Circular-reference K-means, k=3 (FINAL SOLUTION)',
    '  K4                  - Circular-reference K-means, k=4',
    '  Cluster_Attribute_Analysis - Centroid tables (original units) for k=2,3,4',
    '  Chi Square          - Chi-square test: Cluster (k=3) vs categorical variables',
    '  Order with Cluster  - Final order-level cluster assignment (k=3) with categoricals',
    '',
    'Random seed: 24 (used both for the sampling draw and as the fixed starting point',
    'for the circular-reference K-means iterations, so results are reproducible).',
]
for i, line in enumerate(notes, start=2):
    ws2.cell(row=i, column=1, value=line).font = NORMAL_FONT
ws2.column_dimensions['A'].width = 90

# ================= SHEET 3: clean_scaled =================
ws3 = wb.create_sheet('clean_scaled')
cs_headers = ['Order_ID'] + numeric_cols + [f'Z {c}' for c in numeric_cols]
for j, h in enumerate(cs_headers, start=1):
    c = ws3.cell(row=1, column=j, value=h)
    c.font = HEADER_FONT; c.fill = HEADER_FILL; c.alignment = CENTER; c.border = BORDER

raw_col_map = {c: headers.index(c) + 1 for c in numeric_cols}  # 1-indexed column in raw_data
for i in range(2, n+2):
    ws3.cell(row=i, column=1, value=f"='raw_data'!A{i}").font = NORMAL_FONT
    for k, col in enumerate(numeric_cols):
        colnum = 2+k
        src_letter = get_column_letter(raw_col_map[col])
        ws3.cell(row=i, column=colnum, value=f"='raw_data'!{src_letter}{i}").font = NORMAL_FONT

# Z-score formulas referencing AVERAGE/STDEV.S of the raw numeric range (rows 2..n+1 in clean_scaled cols B..H)
last_row = n+1
for k, col in enumerate(numeric_cols):
    src_col = get_column_letter(2+k)      # raw value column in clean_scaled
    z_col = get_column_letter(2+len(numeric_cols)+k)  # z col
    for i in range(2, n+2):
        formula = f"=({src_col}{i}-AVERAGE(${src_col}$2:${src_col}${last_row}))/_xlfn.STDEV.S(${src_col}$2:${src_col}${last_row})"
        ws3.cell(row=i, column=2+len(numeric_cols)+k, value=formula).font = NORMAL_FONT

for j in range(1, len(cs_headers)+1):
    ws3.column_dimensions[get_column_letter(j)].width = 16
ws3.freeze_panes = 'B2'

wb.save('QC_workbook_partial.xlsx')
print('saved partial: raw_data, Notes, clean_scaled')
print('rows:', n, 'last_row:', last_row)

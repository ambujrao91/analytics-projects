# Quick commerce workbook, part 3: Cluster_Attribute_Analysis, Chi Square and Order with
# Cluster sheets.

from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import pandas as pd
import pickle, json

FONT_NAME = 'Calibri'
HEADER_FILL = PatternFill('solid', start_color='1F4E5F', end_color='1F4E5F')
ACCENT_FILL = PatternFill('solid', start_color='DCE9EF', end_color='DCE9EF')
YELLOW_FILL = PatternFill('solid', start_color='FFF3CD', end_color='FFF3CD')
HEADER_FONT = Font(name=FONT_NAME, bold=True, color='FFFFFF', size=11)
LABEL_FONT = Font(name=FONT_NAME, bold=True, size=11)
NORMAL_FONT = Font(name=FONT_NAME, size=11)
TITLE_FONT = Font(name=FONT_NAME, bold=True, size=13, color='1F4E5F')
CENTER = Alignment(horizontal='center', vertical='center', wrap_text=True)
LEFT = Alignment(horizontal='left', vertical='center')
THIN = Side(style='thin', color='BFBFBF')
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

numeric_cols = ['Customer_Age','Order_Value','Delivery_Time_Min','Distance_Km','Items_Count','Customer_Rating','Delivery_Partner_Rating']

wb = load_workbook('QC_workbook_partial2.xlsx')

centroid_data = pickle.load(open('centroid_data.pkl','rb'))
centroids = centroid_data['centroids']
sizes = centroid_data['sizes']

# ============ Cluster_Attribute_Analysis ============
ws = wb.create_sheet('Cluster_Attribute_Analysis')
row = 1
for k in [2,3,4]:
    ws.cell(row=row, column=1, value=f'K={k}').font = LABEL_FONT
    row += 1
    headers = ['Cluster','No. of Orders'] + numeric_cols
    for j, h in enumerate(headers, start=1):
        c = ws.cell(row=row, column=j, value=h)
        c.font = HEADER_FONT; c.fill = HEADER_FILL; c.alignment = CENTER; c.border = BORDER
    row += 1
    cdf = centroids[k]
    sdf = sizes[k]
    for cl in cdf.index:
        ws.cell(row=row, column=1, value=f'Cluster {cl}').font = NORMAL_FONT
        ws.cell(row=row, column=1).fill = ACCENT_FILL
        ws.cell(row=row, column=2, value=int(sdf[cl])).font = NORMAL_FONT
        ws.cell(row=row, column=2).fill = ACCENT_FILL
        for j, col in enumerate(numeric_cols, start=3):
            ws.cell(row=row, column=j, value=float(cdf.loc[cl, col])).font = NORMAL_FONT
            ws.cell(row=row, column=j).fill = ACCENT_FILL
        row += 1
    row += 2

for j in range(1, 10):
    ws.column_dimensions[get_column_letter(j)].width = 16

# ============ Chi Square ============
ws2 = wb.create_sheet('Chi Square')
raw = pd.read_csv('sample_with_cluster.csv')
chi_results = json.load(open('chi_results_xl.json'))

row = 1
ws2.cell(row=row, column=1, value='Chi-Square Tests: Cluster (k=3) vs. Categorical Variables').font = TITLE_FONT
row += 2

# Summary table first
headers = ['Categorical Variable','Chi-Square','Deg. Freedom','p-value',"Cramer's V",'Significant? (5%)']
for j, h in enumerate(headers, start=1):
    c = ws2.cell(row=row, column=j, value=h)
    c.font = HEADER_FONT; c.fill = HEADER_FILL; c.alignment = CENTER; c.border = BORDER
row += 1
for cat in ['Company','City','Product_Category','Payment_Method','Discount_Applied']:
    r = chi_results[cat]
    ws2.cell(row=row, column=1, value=cat).font = NORMAL_FONT
    ws2.cell(row=row, column=2, value=round(r['chi2'],2)).font = NORMAL_FONT
    ws2.cell(row=row, column=3, value=int(r['dof'])).font = NORMAL_FONT
    ws2.cell(row=row, column=4, value=round(r['p'],6)).font = NORMAL_FONT
    ws2.cell(row=row, column=5, value=round(r['cramers_v'],4)).font = NORMAL_FONT
    sig = 'Yes' if r['p'] < 0.05 else 'No'
    ws2.cell(row=row, column=6, value=sig).font = NORMAL_FONT
    for j in range(1,7):
        ws2.cell(row=row, column=j).fill = ACCENT_FILL if row % 2 == 0 else PatternFill(fill_type=None)
        ws2.cell(row=row, column=j).border = BORDER
    row += 1
row += 2

# Crosstabs for each categorical variable
for cat in ['Company','City','Product_Category','Payment_Method']:
    ct = pd.crosstab(raw['Cluster'], raw[cat])
    ws2.cell(row=row, column=1, value=f'Crosstab: Cluster x {cat}').font = LABEL_FONT
    row += 1
    ws2.cell(row=row, column=1, value='Cluster').font = HEADER_FONT
    ws2.cell(row=row, column=1).fill = HEADER_FILL
    ws2.cell(row=row, column=1).border = BORDER
    for j, col in enumerate(ct.columns, start=2):
        c = ws2.cell(row=row, column=j, value=col)
        c.font = HEADER_FONT; c.fill = HEADER_FILL; c.alignment = CENTER; c.border = BORDER
    c = ws2.cell(row=row, column=len(ct.columns)+2, value='Grand Total')
    c.font = HEADER_FONT; c.fill = HEADER_FILL; c.alignment = CENTER; c.border = BORDER
    row += 1
    for cl in ct.index:
        ws2.cell(row=row, column=1, value=int(cl)).font = NORMAL_FONT
        ws2.cell(row=row, column=1).fill = ACCENT_FILL
        ws2.cell(row=row, column=1).border = BORDER
        for j, col in enumerate(ct.columns, start=2):
            ws2.cell(row=row, column=j, value=int(ct.loc[cl, col])).font = NORMAL_FONT
            ws2.cell(row=row, column=j).border = BORDER
        ws2.cell(row=row, column=len(ct.columns)+2, value=int(ct.loc[cl].sum())).font = NORMAL_FONT
        ws2.cell(row=row, column=len(ct.columns)+2).fill = YELLOW_FILL
        ws2.cell(row=row, column=len(ct.columns)+2).border = BORDER
        row += 1
    # grand total row
    ws2.cell(row=row, column=1, value='Grand Total').font = LABEL_FONT
    ws2.cell(row=row, column=1).fill = YELLOW_FILL
    for j, col in enumerate(ct.columns, start=2):
        ws2.cell(row=row, column=j, value=int(ct[col].sum())).font = LABEL_FONT
        ws2.cell(row=row, column=j).fill = YELLOW_FILL
    ws2.cell(row=row, column=len(ct.columns)+2, value=int(ct.values.sum())).font = LABEL_FONT
    ws2.cell(row=row, column=len(ct.columns)+2).fill = YELLOW_FILL
    row += 3

for j in range(1, 16):
    ws2.column_dimensions[get_column_letter(j)].width = 15

# ============ Order with Cluster ============
ws3 = wb.create_sheet('Order with Cluster')
cols_out = ['Order_ID','Company','City','Product_Category','Payment_Method','Discount_Applied','Cluster']
for j, h in enumerate(cols_out, start=1):
    c = ws3.cell(row=1, column=j, value=h)
    c.font = HEADER_FONT; c.fill = HEADER_FILL; c.alignment = CENTER; c.border = BORDER
for i, r in enumerate(raw[cols_out].itertuples(index=False), start=2):
    for j, val in enumerate(r, start=1):
        c = ws3.cell(row=i, column=j, value=val)
        c.font = NORMAL_FONT
        c.border = BORDER
for j in range(1, len(cols_out)+1):
    ws3.column_dimensions[get_column_letter(j)].width = 16
ws3.freeze_panes = 'A2'

wb.save('QC_workbook_final.xlsx')
print('saved final workbook')

from openpyxl import load_workbook
wb = load_workbook('QC_workbook_final.xlsx')
wb.calculation.iterate = True
wb.calculation.iterateCount = 100
wb.calculation.iterateDelta = 0.0001

# reorder sheets to match dog-breed workbook style
order = ['raw_data','Notes','clean_scaled','K2','K3 Final Cluster','K4','Cluster_Attribute_Analysis','Chi Square','Order with Cluster']
wb._sheets = [wb[name] for name in order]
for name in order:
    print(name)
wb.save('QC_workbook_final.xlsx')
print('reordered and saved')

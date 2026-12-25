# Dog breeds: converged centroids in original units and cluster sizes for k = 2, 3, 4
# (Cluster_Attribute_Analysis sheet, used to pick k = 3), and IFERROR guards on the centroid
# formulas so empty clusters cannot break the circular calculation.

import openpyxl
wb = openpyxl.load_workbook('final_v3_circular_cached.xlsx')

# Remove the explanatory text rows (A1:A4) from each circular sheet -- notes will go in the report instead
for k in [2,3,4]:
    ws = wb[f'k{k}_Circular']
    for r in [1,2,3,4]:
        ws.cell(row=r, column=1, value=None)

wb.save('final_v4_notes_removed.xlsx')
print("done")

import pickle
import numpy as np

with open('kmeans_results.pkl','rb') as f:
    d = pickle.load(f)
results, df = d['results'], d['df']

raw_cols = ['Avg. Weight, kg','Adapts Well To Apartment Living','Amount Of Shedding',
            'Physical Needs','Energy Level','Exercise Needs','Potential For Playfulness']
means = df[raw_cols].mean().values
stds = df[raw_cols].std(ddof=1).values

summary = {}
for k in [2,3,4]:
    r = results[k]
    centroids_orig = r['centroids'] * stds + means
    summary[k] = dict(sizes=r['sizes'], centroids_orig=centroids_orig,
                       within=r['within_spread'], between=r['between_sep'])
    print(f"k={k}")
    for j in range(k):
        print(f"  Cluster {j+1} (n={r['sizes'][j]}): ", dict(zip(raw_cols, np.round(centroids_orig[j],2))))

with open('cluster_attr_summary.pkl','wb') as f:
    pickle.dump(dict(summary=summary, raw_cols=raw_cols), f)

import openpyxl
import pickle

with open('cluster_attr_summary.pkl','rb') as f:
    d = pickle.load(f)
summary, raw_cols = d['summary'], d['raw_cols']

wb = openpyxl.load_workbook('final_v4_notes_removed.xlsx')
if 'Cluster_Attribute_Analysis' in wb.sheetnames:
    del wb['Cluster_Attribute_Analysis']
ws = wb.create_sheet('Cluster_Attribute_Analysis', 2)  # place right after dogs_clean_file

ws['A1'] = 'This sheet shows each cluster\'s attribute profile and size for k=2, 3, and 4 -- use this to decide which k to carry forward.'

row = 3
for k in [2,3,4]:
    s = summary[k]
    ws.cell(row=row, column=1, value=f'k = {k}   |   Within-cluster spread: {s["within"]:.3f}   |   Between-cluster separation: {s["between"]:.3f}')
    row += 1
    ws.cell(row=row, column=1, value='Cluster')
    ws.cell(row=row, column=2, value='No. of Breeds')
    for i, rn in enumerate(raw_cols):
        ws.cell(row=row, column=3+i, value=rn)
    row += 1
    for j in range(k):
        ws.cell(row=row, column=1, value=f'Cluster {j+1}')
        ws.cell(row=row, column=2, value=s['sizes'][j])
        for i in range(7):
            ws.cell(row=row, column=3+i, value=round(float(s['centroids_orig'][j][i]), 2))
        row += 1
    row += 2

# widen columns for readability
for col_idx in range(1, 11):
    ws.column_dimensions[openpyxl.utils.get_column_letter(col_idx)].width = 20

wb.save('final_v5_with_attribute_analysis.xlsx')
print("saved, sheets:", wb.sheetnames)

import openpyxl
wb = openpyxl.load_workbook('final_v5_with_attribute_analysis.xlsx')

for k in [2,3,4]:
    ws = wb[f'k{k}_Circular']
    for r in [1,2,3,4]:
        for c in [1,2]:
            ws.cell(row=r, column=c).value = None

wb.save('final_v6_clean_notes.xlsx')

# verify immediately
wb2 = openpyxl.load_workbook('final_v6_clean_notes.xlsx')
for k in [2,3,4]:
    ws = wb2[f'k{k}_Circular']
    print(f"k{k}_Circular rows 1-4, col A:", [ws.cell(row=r,column=1).value for r in range(1,5)])

import openpyxl
from openpyxl.utils import get_column_letter

wb = openpyxl.load_workbook('final_v6_clean_notes.xlsx')

layout = {2: dict(data_start=6, cluster_col=18, label_col=21),
          3: dict(data_start=6, cluster_col=19, label_col=22),
          4: dict(data_start=6, cluster_col=20, label_col=23)}
n_rows = 391

for k in [2,3,4]:
    ws = wb[f'k{k}_Circular']
    lay = layout[k]
    cluster_letter = get_column_letter(lay['cluster_col'])
    label_col = lay['label_col']
    for j in range(k):
        crow = 2+j
        for i in range(7):
            col_letter = get_column_letter(9+i)
            target_col = get_column_letter(label_col+1+i)
            self_ref = f"{target_col}{crow}"
            formula = (f"=IFERROR(AVERAGEIF(${cluster_letter}${lay['data_start']}:${cluster_letter}${lay['data_start']+n_rows-1}, "
                       f"{j+1}, ${col_letter}${lay['data_start']}:${col_letter}${lay['data_start']+n_rows-1}), {self_ref})")
            ws.cell(row=crow, column=label_col+1+i, value=formula)

wb.save('final_v7_iferror_fix.xlsx')
print("saved")

import zipfile
import xml.etree.ElementTree as ET
import pickle
from openpyxl.utils import get_column_letter
import re

ns = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
ET.register_namespace('', ns['m'])

with open('genuine_data_all_k.pkl','rb') as f:
    genuine_data = pickle.load(f)

src = 'final_v7_iferror_fix.xlsx'
with zipfile.ZipFile(src) as z:
    wb_xml = z.read('xl/workbook.xml').decode('utf-8')
    rels = z.read('xl/_rels/workbook.xml.rels').decode('utf-8')

sheet_ids = dict(re.findall(r'<sheet [^>]*name="([^"]+)"[^>]*r:id="(rId\d+)"', wb_xml))
rel_targets = {}
for m in re.finditer(r'<Relationship [^>]*Target="([^"]+)"[^>]*Id="(rId\d+)"', rels):
    rel_targets[m.group(2)] = m.group(1)
sheet_files = {}
for name, rid in sheet_ids.items():
    t = rel_targets[rid].lstrip('/')
    if not t.startswith('xl/'):
        t = 'xl/' + t
    sheet_files[name] = t
print(sheet_files)

n_rows = 391
layout = {2: dict(data_start=6, dist_start=16, cluster_col=18, label_col=21),
          3: dict(data_start=6, dist_start=16, cluster_col=19, label_col=22),
          4: dict(data_start=6, dist_start=16, cluster_col=20, label_col=23)}

def get_cell(row_elem, ref):
    for c in row_elem.findall('m:c', ns):
        if c.get('r') == ref:
            return c
    return None

patched_sheet_xml = {}
with zipfile.ZipFile(src) as zin:
    for k in [2,3,4]:
        fname = sheet_files[f'k{k}_Circular']
        xml_str = zin.read(fname).decode('utf-8')
        tree = ET.fromstring(xml_str)
        sheetData = tree.find('m:sheetData', ns)
        rows_by_num = {int(r.get('r')): r for r in sheetData.findall('m:row', ns)}

        gd = genuine_data[k]
        lay = layout[k]
        data_start, dist_start, cluster_col, label_col = lay['data_start'], lay['dist_start'], lay['cluster_col'], lay['label_col']
        count = 0
        for i in range(n_rows):
            excel_row = data_start + i
            row_elem = rows_by_num.get(excel_row)
            if row_elem is None: continue
            for j in range(k):
                col_letter = get_column_letter(dist_start+j)
                ref = f'{col_letter}{excel_row}'
                c = get_cell(row_elem, ref)
                if c is not None:
                    v = c.find('m:v', ns)
                    if v is None:
                        v = ET.SubElement(c, '{%s}v' % ns['m'])
                    v.text = str(gd['dists_round2'][i][j])
                    count += 1
            cluster_letter = get_column_letter(cluster_col)
            ref = f'{cluster_letter}{excel_row}'
            c = get_cell(row_elem, ref)
            if c is not None:
                v = c.find('m:v', ns)
                if v is None:
                    v = ET.SubElement(c, '{%s}v' % ns['m'])
                v.text = str(int(gd['labels_round1'][i]))
                count += 1
        for j in range(k):
            crow = 2+j
            row_elem = rows_by_num.get(crow)
            for i in range(7):
                col_letter = get_column_letter(label_col+1+i)
                ref = f'{col_letter}{crow}'
                c = get_cell(row_elem, ref)
                if c is not None:
                    v = c.find('m:v', ns)
                    if v is None:
                        v = ET.SubElement(c, '{%s}v' % ns['m'])
                    v.text = str(gd['centroids_round2'][j][i])
                    count += 1
        print(f"k={k}: patched {count} cells")
        patched_sheet_xml[fname] = ET.tostring(tree, encoding='UTF-8', xml_declaration=True)

dst = 'final_v8_iferror_cached.xlsx'
with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as zout:
    for item in zin.namelist():
        if item in patched_sheet_xml:
            zout.writestr(item, patched_sheet_xml[item])
        else:
            zout.writestr(item, zin.read(item))
print("saved", dst)

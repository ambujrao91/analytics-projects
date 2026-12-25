# Dog breeds: builds the Excel workbook with one circular-reference K-means sheet per k
# (seed centroids, AVERAGEIF centroids, MATCH(MIN()) cluster column, iterative calculation).

# ---- Block 1: fresh workbook + genuine seed / round-1 / round-2 data ----
import openpyxl
from openpyxl.workbook.properties import CalcProperties
from openpyxl.utils import get_column_letter
import pickle
import numpy as np

with open('kmeans_results.pkl','rb') as f:
    d = pickle.load(f)
results, X, names = d['results'], d['X'], d['names']

# Start fresh: copy raw_data and dogs_clean_file from the original clean source
src = openpyxl.load_workbook('dogs_cleaned_v2.xlsx')
wb = openpyxl.Workbook()
wb.remove(wb.active)

def copy_sheet(src_ws, wb, name):
    ws = wb.create_sheet(name)
    for row in src_ws.iter_rows():
        for cell in row:
            if cell.value is not None:
                ws.cell(row=cell.row, column=cell.column, value=cell.value)
    return ws

copy_sheet(src['raw_data'], wb, 'raw_data')
copy_sheet(src['dogs_clean_file'], wb, 'dogs_clean_file')

z_cols_letters = ['K','L','M','N','O','P','Q']
raw_cols_letters = ['D','E','F','G','H','I','J']
raw_names = ['Avg. Weight, kg','Adapts Well To Apartment Living','Amount Of Shedding',
             'Physical Needs','Energy Level','Exercise Needs','Potential For Playfulness']
n_rows = 391

genuine_data = {}

for k in [2,3,4]:
    seed_names = results[k]['seed_breeds']
    seed_idx = [int(np.where(names==nm)[0][0]) for nm in seed_names]
    seed_centroids = X[seed_idx]

    # STEP 1: genuine rough guess (distance to seed breeds only)
    dists_round1 = np.array([np.linalg.norm(X - c, axis=1) for c in seed_centroids]).T
    labels_round1 = np.argmin(dists_round1, axis=1) + 1

    # STEP 2: centroid computed FROM that rough guess (still non-circular at this point)
    centroids_round2 = np.array([X[labels_round1==j+1].mean(axis=0) for j in range(k)])
    dists_round2 = np.array([np.linalg.norm(X - c, axis=1) for c in centroids_round2]).T

    genuine_data[k] = dict(seed_names=seed_names, seed_idx=seed_idx,
                           labels_round1=labels_round1, centroids_round2=centroids_round2,
                           dists_round2=dists_round2)
    sizes = [int((labels_round1==j+1).sum()) for j in range(k)]
    print(f"k={k}: seeds={seed_names}, round1 sizes={sizes}")

with open('genuine_data_all_k.pkl','wb') as f:
    pickle.dump(genuine_data, f)

wb.save('final_v1_base.xlsx')
print("base saved")

# ---- Block 2: circular-reference sheets for k=2,3,4 ----
import openpyxl
from openpyxl.workbook.properties import CalcProperties
from openpyxl.utils import get_column_letter
import pickle

with open('genuine_data_all_k.pkl','rb') as f:
    genuine_data = pickle.load(f)

wb = openpyxl.load_workbook('final_v1_base.xlsx')

raw_cols_letters = ['D','E','F','G','H','I','J']
z_cols_letters   = ['K','L','M','N','O','P','Q']
raw_names = ['Avg. Weight, kg','Adapts Well To Apartment Living','Amount Of Shedding',
             'Physical Needs','Energy Level','Exercise Needs','Potential For Playfulness']
n_rows = 391

for k in [2,3,4]:
    gd = genuine_data[k]
    sheet_name = f'k{k}_Circular'
    ws = wb.create_sheet(sheet_name)

    ws['A1'] = f'k={k} CIRCULAR REFERENCE METHOD'
    ws['A2'] = f"Step 1: assumed seed breeds = {', '.join(gd['seed_names'])}"
    ws['A3'] = 'Step 2: centroid calculated from Step-1 grouping (AVERAGEIF). Step 3: Cluster column replaced with live MATCH/MIN formula (circular). Step 4: Iterative calculation ON (100 iterations) at workbook level.'

    hdr = 5
    ws.cell(row=hdr, column=1, value='Breed Name')
    for i, rn in enumerate(raw_names):
        ws.cell(row=hdr, column=2+i, value=rn)
    for i, rn in enumerate(raw_names):
        ws.cell(row=hdr, column=9+i, value='Z '+rn)
    dist_start = 16
    for j in range(k):
        ws.cell(row=hdr, column=dist_start+j, value=f'Dist_C{j+1}')
    cluster_col = dist_start + k
    ws.cell(row=hdr, column=cluster_col, value='Cluster')

    data_start = hdr+1
    for i in range(n_rows):
        r = data_start+i
        excel_r = i+2
        ws.cell(row=r, column=1, value=f"='dogs_clean_file'!A{excel_r}")
        for j, cl in enumerate(raw_cols_letters):
            ws.cell(row=r, column=2+j, value=f"='dogs_clean_file'!{cl}{excel_r}")
        for j, cl in enumerate(z_cols_letters):
            ws.cell(row=r, column=9+j, value=f"='dogs_clean_file'!{cl}{excel_r}")
        # STEP 3: live circular formula
        dcols_letters = [get_column_letter(dist_start+j) for j in range(k)]
        drange = f"{dcols_letters[0]}{r}:{dcols_letters[-1]}{r}"
        ws.cell(row=r, column=cluster_col, value=f"=MATCH(MIN({drange}),{drange},0)")

    label_col = cluster_col + 3
    ws.cell(row=1, column=label_col, value='Centroid (circular, AVERAGEIF on Cluster col)')
    for i, rn in enumerate(raw_names):
        ws.cell(row=1, column=label_col+1+i, value='Z '+rn)
    cluster_letter = get_column_letter(cluster_col)
    for j in range(k):
        crow = 2+j
        ws.cell(row=crow, column=label_col, value=f"Centroid {j+1} (avg of Cluster {j+1})")
        for i in range(7):
            col_letter = get_column_letter(9+i)
            formula = (f"=AVERAGEIF(${cluster_letter}${data_start}:${cluster_letter}${data_start+n_rows-1}, "
                       f"{j+1}, ${col_letter}${data_start}:${col_letter}${data_start+n_rows-1})")
            ws.cell(row=crow, column=label_col+1+i, value=formula)

    centroid_z_start = label_col+1
    for i in range(n_rows):
        r = data_start+i
        zrange = f"I{r}:O{r}"
        for j in range(k):
            crow = 2+j
            crange = f"{get_column_letter(centroid_z_start)}{crow}:{get_column_letter(centroid_z_start+6)}{crow}"
            ws.cell(row=r, column=dist_start+j, value=f"=SQRT(SUMXMY2({zrange}, {crange}))")

    ws['A4'] = f"__META__ data_start={data_start},dist_start={dist_start},cluster_col={cluster_col},label_col={label_col},k={k}"

wb.calculation = CalcProperties(iterate=True, iterateCount=100, iterateDelta=0.001, fullCalcOnLoad=False, calcMode='auto')
wb.save('final_v2_circular_all_k.xlsx')
print("saved:", wb.sheetnames)

import zipfile
import xml.etree.ElementTree as ET
import pickle
from openpyxl.utils import get_column_letter
import re

ns = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
ET.register_namespace('', ns['m'])

with open('genuine_data_all_k.pkl','rb') as f:
    genuine_data = pickle.load(f)

src = 'final_v2_circular_all_k.xlsx'
with zipfile.ZipFile(src) as z:
    wb_xml = z.read('xl/workbook.xml').decode('utf-8')
    rels = z.read('xl/_rels/workbook.xml.rels').decode('utf-8')

sheet_ids = dict(re.findall(r'<sheet [^>]*name="([^"]+)"[^>]*r:id="(rId\d+)"', wb_xml))
rel_targets = {}
for m in re.finditer(r'<Relationship [^>]*Target="([^"]+)"[^>]*Id="(rId\d+)"', rels):
    target, rid = m.group(1), m.group(2)
    rel_targets[rid] = target
sheet_files = {}
for name, rid in sheet_ids.items():
    t = rel_targets[rid]
    t = t.lstrip('/')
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

dst = 'final_v3_circular_cached.xlsx'
with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as zout:
    for item in zin.namelist():
        if item in patched_sheet_xml:
            zout.writestr(item, patched_sheet_xml[item])
        else:
            zout.writestr(item, zin.read(item))
print("saved", dst)

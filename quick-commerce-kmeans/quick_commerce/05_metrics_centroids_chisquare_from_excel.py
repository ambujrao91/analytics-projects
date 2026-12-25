# Quick commerce: reads the converged clusters back from the workbook and computes the SS ratio
# and silhouette for k = 2, 3, 4, centroid and size tables, and chi-square with Cramer's V for
# the k = 3 clusters against company, city, category, payment method and discount use.
# Final k = 3 sizes: 242 / 252 / 306.

# ---- Block 1: heterogeneity metrics from converged Excel clusters ----
from openpyxl import load_workbook
from openpyxl.utils import column_index_from_string
import pandas as pd, numpy as np
from sklearn.metrics import silhouette_score

wb = load_workbook('test_recalc3.xlsx', data_only=True)
zcols_letters = ['I','J','K','L','M','N','O']

results = {}
for sheet, k, ccol_letter in [('K2',2,'R'), ('K3 Final Cluster',3,'S'), ('K4',4,'T')]:
    ws = wb[sheet]
    ccol = column_index_from_string(ccol_letter)
    data = []
    for i in range(2, 802):
        row = [ws.cell(row=i, column=column_index_from_string(l)).value for l in zcols_letters]
        cl = ws.cell(row=i, column=ccol).value
        data.append(row + [cl])
    dfk = pd.DataFrame(data, columns=zcols_letters+['Cluster'])
    X = dfk[zcols_letters].values.astype(float)
    labels = dfk['Cluster'].values

    overall_mean = X.mean(axis=0)
    total_ss = ((X-overall_mean)**2).sum()
    within_ss = 0
    for c in np.unique(labels):
        Xc = X[labels==c]
        within_ss += ((Xc-Xc.mean(axis=0))**2).sum()
    between_ss = total_ss - within_ss
    ratio = between_ss/total_ss
    sil = silhouette_score(X, labels)
    results[k] = dict(within=within_ss, between=between_ss, ratio=ratio, sil=sil)
    print(f'k={k}: within={within_ss:.2f} between={between_ss:.2f} ratio={ratio:.4f} sil={sil:.4f}')

import json
json.dump({str(k):v for k,v in results.items()}, open('k_metrics.json','w'))

# ---- Block 2: centroid and size tables in original units ----
from openpyxl import load_workbook
from openpyxl.utils import column_index_from_string
import pandas as pd, numpy as np

wb = load_workbook('test_recalc3.xlsx', data_only=True)
raw_cols_letters = ['B','C','D','E','F','G','H']  # original units in K sheets
numeric_cols = ['Customer_Age','Order_Value','Delivery_Time_Min','Distance_Km','Items_Count','Customer_Rating','Delivery_Partner_Rating']

centroid_tables = {}
size_tables = {}
for sheet, k, ccol_letter in [('K2',2,'R'), ('K3 Final Cluster',3,'S'), ('K4',4,'T')]:
    ws = wb[sheet]
    ccol = column_index_from_string(ccol_letter)
    data = []
    for i in range(2, 802):
        row = [ws.cell(row=i, column=column_index_from_string(l)).value for l in raw_cols_letters]
        cl = ws.cell(row=i, column=ccol).value
        data.append(row + [cl])
    dfk = pd.DataFrame(data, columns=numeric_cols+['Cluster'])
    centroids = dfk.groupby('Cluster')[numeric_cols].mean().round(2)
    sizes = dfk['Cluster'].value_counts().sort_index()
    centroid_tables[k] = centroids
    size_tables[k] = sizes
    print(f'--- k={k} ---')
    print(centroids)
    print(sizes)
    print()

import pickle
pickle.dump({'centroids':centroid_tables,'sizes':size_tables}, open('centroid_data.pkl','wb'))

# ---- Block 3: chi-square tests on the Excel-derived k=3 clusters ----
from openpyxl import load_workbook
from openpyxl.utils import column_index_from_string
import pandas as pd, numpy as np
from scipy.stats import chi2_contingency

wb = load_workbook('test_recalc3.xlsx', data_only=True)
ws = wb['K3 Final Cluster']
ccol = column_index_from_string('S')
clusters = [ws.cell(row=i, column=ccol).value for i in range(2, 802)]

raw = pd.read_csv('sample_data.csv')
raw['Cluster'] = clusters

cat_cols = ['Company','City','Product_Category','Payment_Method','Discount_Applied']
chi_results = {}
for cat in cat_cols:
    ct = pd.crosstab(raw['Cluster'], raw[cat])
    chi2, p, dof, exp = chi2_contingency(ct)
    n = ct.values.sum()
    k_ = min(ct.shape)-1
    v = np.sqrt((chi2/n)/k_)
    chi_results[cat] = dict(chi2=chi2, dof=dof, p=p, cramers_v=v)
    print(f'{cat}: chi2={chi2:.2f} dof={dof} p={p:.6g} CramerV={v:.4f}')

raw.to_csv('sample_with_cluster.csv', index=False)
import json
json.dump({k:{kk:float(vv) for kk,vv in v.items()} for k,v in chi_results.items()}, open('chi_results_xl.json','w'))

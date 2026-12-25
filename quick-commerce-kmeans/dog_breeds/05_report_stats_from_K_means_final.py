# Dog breeds: from the final Excel workbook, computes chi-square, p-value and Cramer's V for
# cluster (k = 3) vs dog size and breed group, plus the between/total SS ratio and silhouette
# for k = 2, 3, 4.

# ---- Block 1: chi-square stats ----
import pandas as pd, numpy as np
from scipy.stats import chi2_contingency

df = pd.read_excel('data/K_means_final.xlsx', sheet_name='Breed with Cluster')

# Chi-square: Cluster vs Dog Size
ct1 = pd.crosstab(df['Cluster'], df['Dog Size'])
chi2_1, p1, dof1, exp1 = chi2_contingency(ct1)
n = ct1.values.sum()
k1 = min(ct1.shape)-1
v1 = np.sqrt((chi2_1/n)/k1)
print('Cluster vs Dog Size:', chi2_1, dof1, p1, 'CramerV=', v1)
print(ct1)
print()

# Chi-square: Cluster vs Dog Breed Group
ct2 = pd.crosstab(df['Cluster'], df['Dog Breed Group'])
chi2_2, p2, dof2, exp2 = chi2_contingency(ct2)
k2 = min(ct2.shape)-1
v2 = np.sqrt((chi2_2/n)/k2)
print('Cluster vs Dog Breed Group:', chi2_2, dof2, p2, 'CramerV=', v2)
print(ct2)

# ---- Block 2: heterogeneity and silhouette from Excel cluster assignments ----
import pandas as pd, numpy as np
from sklearn.metrics import silhouette_score

zcols = ['Z Avg. Weight, kg','Z Adapts Well To Apartment Living','Z Amount Of Shedding','Z Physical Needs','Z Energy Level','Z Exercise Needs','Z Potential For Playfulness']

def load(sheet):
    df = pd.read_excel('data/K_means_final.xlsx', sheet_name=sheet, header=4)
    df = df[['Breed Name']+zcols+['Cluster']].dropna(subset=['Breed Name'])
    return df

k2 = load('K2')
k3 = load('K3 Final Cluster')
k4 = load('K4')

for name, d in [('k2',k2),('k3',k3),('k4',k4)]:
    print(name, d.shape, d['Cluster'].value_counts().to_dict())

def het_metrics(d):
    X = d[zcols].values.astype(float)
    labels = d['Cluster'].values
    overall_mean = X.mean(axis=0)
    total_ss = ((X-overall_mean)**2).sum()
    within_ss = 0
    for c in np.unique(labels):
        Xc = X[labels==c]
        within_ss += ((Xc - Xc.mean(axis=0))**2).sum()
    between_ss = total_ss - within_ss
    ratio = between_ss/total_ss
    sil = silhouette_score(X, labels)
    return within_ss, between_ss, total_ss, ratio, sil

for name, d in [('k2',k2),('k3',k3),('k4',k4)]:
    w,b,t,r,s = het_metrics(d)
    print(name, 'within=',round(w,2),'between=',round(b,2),'ratio=',round(r,4),'sil=',round(s,4))

# Quick commerce: K-means (scikit-learn, seed 42) on all ~947,752 orders for k = 2, 3, 4 on
# seven z-scaled numeric fields. Compares the SS ratio and silhouette (on a 20,000-row sample),
# writes centroids, sizes, and chi-square with Cramer's V against five categorical fields.
# The Excel model and the report use the 800-order sample built in scripts 02 to 06.

# ---- Block 1: load the Excel upload and save as parquet ----
import pandas as pd
df = pd.read_excel('data/quick_commerce_data_modified_cleaned_csv.xlsx')
df.to_parquet('work/qc_data.parquet')
print('saved', df.shape)

# ---- Block 2: cluster_analysis.py (k=2,3,4 comparison) ----
import pandas as pd, numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from scipy.stats import chi2_contingency
import json

SEED = 42
np.random.seed(SEED)

df = pd.read_parquet('work/qc_data.parquet')

# Sample for computational efficiency + silhouette (947k rows) - use a representative random sample
# for silhouette computation, but fit KMeans on full data (fast enough with MiniBatch not needed, KMeans full is fine)
numeric_cols = ['Customer_Age','Order_Value','Delivery_Time_Min','Distance_Km','Items_Count','Customer_Rating','Delivery_Partner_Rating']
cat_cols = ['Company','City','Product_Category','Payment_Method','Discount_Applied']

X = df[numeric_cols].copy()
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

results = {}
for k in [2,3,4]:
    km = KMeans(n_clusters=k, random_state=SEED, n_init=10)
    labels = km.fit_predict(X_scaled)
    inertia = km.inertia_  # within-cluster SS
    # between-cluster SS
    overall_mean = X_scaled.mean(axis=0)
    total_ss = ((X_scaled - overall_mean)**2).sum()
    between_ss = total_ss - inertia
    ratio = between_ss/total_ss
    # silhouette on a sample (947k too large for full silhouette)
    rng = np.random.RandomState(SEED)
    sample_idx = rng.choice(len(X_scaled), size=20000, replace=False)
    sil = silhouette_score(X_scaled[sample_idx], labels[sample_idx])
    sizes = pd.Series(labels).value_counts().sort_index().to_dict()
    results[k] = dict(inertia=inertia, between_ss=between_ss, total_ss=total_ss, ratio=ratio, sil=sil, sizes=sizes, labels=labels, model=km)
    print(f"k={k}: within_SS={inertia:.1f} between_SS={between_ss:.1f} ratio={ratio:.4f} silhouette={sil:.4f} sizes={sizes}")

# Save for later reuse
import pickle
with open('work/analysis/results.pkl','wb') as f:
    pickle.dump({'results':results,'scaler':scaler,'numeric_cols':numeric_cols,'cat_cols':cat_cols}, f)

# ---- Block 3: marginal gains in between-SS ratio ----
import pickle
with open('results.pkl','rb') as f:
    d = pickle.load(f)
res = d['results']
for k in [2,3,4]:
    print(k, 'ratio', round(res[k]['ratio'],4))
print()
print('marginal gain 2->3:', res[3]['ratio']-res[2]['ratio'])
print('marginal gain 3->4:', res[4]['ratio']-res[3]['ratio'])

# ---- Block 4: final k=3 centroids, sizes, chi-square tests ----
import pandas as pd, numpy as np, pickle
from scipy.stats import chi2_contingency

with open('results.pkl','rb') as f:
    d = pickle.load(f)
res = d['results']; scaler = d['scaler']; numeric_cols = d['numeric_cols']; cat_cols = d['cat_cols']

df = pd.read_parquet('work/qc_data.parquet')
k = 3
labels = res[k]['labels']
df['Cluster'] = labels

# Centroid table in ORIGINAL units (not scaled) for interpretability
centroids_orig = df.groupby('Cluster')[numeric_cols].mean().round(2)
print("=== Centroid table (original units) ===")
print(centroids_orig.T)

print()
sizes = df['Cluster'].value_counts().sort_index()
pct = (sizes/len(df)*100).round(2)
print("=== Cluster sizes ===")
print(pd.DataFrame({'Size':sizes, 'Pct':pct}))

print()
print("=== Scaled centroids (from KMeans, for reference) ===")
scaled_centroids = pd.DataFrame(res[k]['model'].cluster_centers_, columns=numeric_cols)
print(scaled_centroids.round(3))

# Chi-square tests
print()
print("=== Chi-square tests: Cluster vs categorical variables ===")
chi_results = {}
for cat in cat_cols:
    ct = pd.crosstab(df['Cluster'], df[cat])
    chi2, p, dof, exp = chi2_contingency(ct)
    n = ct.values.sum()
    k_ = min(ct.shape)-1
    cramers_v = np.sqrt((chi2/n) / k_) if k_>0 else np.nan
    chi_results[cat] = dict(chi2=chi2, p=p, dof=dof, cramers_v=cramers_v)
    print(f"{cat}: chi2={chi2:.2f}, dof={dof}, p={p:.6g}, Cramer's V={cramers_v:.4f}")

centroids_orig.to_csv('centroids.csv')
sizes.to_csv('sizes.csv')
df[['Order_ID','Cluster']].to_csv('cluster_assignments.csv', index=False)

import json
with open('chi_results.json','w') as f:
    json.dump({k:{kk:float(vv) for kk,vv in v.items()} for k,v in chi_results.items()}, f, indent=2)

df.to_parquet('qc_data_clustered.parquet')

# ---- Block 5: which categories drive the chi-square association ----
import pandas as pd
df = pd.read_parquet('qc_data_clustered.parquet')
# Company x Cluster crosstab (row %) to understand chi-square driver
ct = pd.crosstab(df['Company'], df['Cluster'], normalize='index')*100
print(ct.round(1))
print()
ct2 = pd.crosstab(df['City'], df['Cluster'], normalize='index')*100
print(ct2.round(1))
print()
ct3 = pd.crosstab(df['Discount_Applied'], df['Cluster'], normalize='index')*100
print(ct3.round(1))

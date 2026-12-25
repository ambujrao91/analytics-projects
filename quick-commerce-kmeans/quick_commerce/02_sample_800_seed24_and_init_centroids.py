# Quick commerce: draws the 800-order sample (seed 24), checks it shows the same k = 3 pattern,
# and picks k-means++ starting rows for the Excel K-means.

# ---- Block 1: seeded sample of 800 orders ----
import pandas as pd, numpy as np

df = pd.read_parquet('qc_data.parquet')
print(df.shape)

SEED = 24
np.random.seed(SEED)
sample = df.sample(n=800, random_state=SEED).reset_index(drop=True)
print(sample.shape)
print(sample.head())
sample.to_parquet('work/qc_sample.parquet')

# ---- Block 2: check the sample reproduces the full-data pattern ----
import pandas as pd, numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

df = pd.read_parquet('qc_sample.parquet')
numeric_cols = ['Customer_Age','Order_Value','Delivery_Time_Min','Distance_Km','Items_Count','Customer_Rating','Delivery_Partner_Rating']
X = df[numeric_cols].values
scaler = StandardScaler()
Xs = scaler.fit_transform(X)

for k in [2,3,4]:
    km = KMeans(n_clusters=k, random_state=24, n_init=10)
    labels = km.fit_predict(Xs)
    inertia = km.inertia_
    overall_mean = Xs.mean(axis=0)
    total_ss = ((Xs-overall_mean)**2).sum()
    between = total_ss - inertia
    ratio = between/total_ss
    sil = silhouette_score(Xs, labels)
    sizes = pd.Series(labels).value_counts().sort_index().to_dict()
    print(f"k={k}: ratio={ratio:.4f} sil={sil:.4f} sizes={sizes}")

# ---- Block 3: reference stats and sklearn labels on the sample ----
import pandas as pd, numpy as np

df = pd.read_parquet('qc_sample.parquet')
numeric_cols = ['Customer_Age','Order_Value','Delivery_Time_Min','Distance_Km','Items_Count','Customer_Rating','Delivery_Partner_Rating']

# Compute Z-scaled values in python first (for good starting centroids),
# but final workbook will have Excel formulas for these
means = df[numeric_cols].mean()
stds = df[numeric_cols].std()
print(means)
print(stds)

# Pick good starting centroids for k=2,3,4 using KMeans++ style seeds (we'll hardcode as initial reference points)
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
X = df[numeric_cols].values
scaler = StandardScaler()
Xs = scaler.fit_transform(X)

for k in [2,3,4]:
    km = KMeans(n_clusters=k, random_state=24, n_init=10)
    labels = km.fit_predict(Xs)
    print(f'k={k} centers (scaled):')
    print(km.cluster_centers_)
    df[f'Cluster_K{k}_sklearn'] = labels + 1  # 1-indexed to match dog breed style

df.to_parquet('work/qc_sample_labeled.parquet')

# ---- Block 4: export sample for the workbook build (run in excel_build/) ----
import pandas as pd
df = pd.read_parquet('work/qc_sample_labeled.parquet')
cols = ['Order_ID','Company','City','Customer_Age','Order_Value','Delivery_Time_Min','Distance_Km','Items_Count','Product_Category','Payment_Method','Customer_Rating','Discount_Applied','Delivery_Partner_Rating']
df = df[cols]
df.to_csv('sample_data.csv', index=False)
print(df.shape)
print(df.dtypes)

# ---- Block 5: kmeans++ initial centroid rows (seed 24) ----
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import kmeans_plusplus
import numpy as np

df = pd.read_csv('sample_data.csv')
numeric_cols = ['Customer_Age','Order_Value','Delivery_Time_Min','Distance_Km','Items_Count','Customer_Rating','Delivery_Partner_Rating']
X = df[numeric_cols].values
scaler = StandardScaler()
Xs = scaler.fit_transform(X)

result = {}
for k in [2,3,4]:
    centers, indices = kmeans_plusplus(Xs, n_clusters=k, random_state=24)
    result[k] = indices.tolist()
    print(k, indices.tolist())
import json
json.dump(result, open('init_indices.json','w'))

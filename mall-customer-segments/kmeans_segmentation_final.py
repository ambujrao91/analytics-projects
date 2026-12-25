# Mall customer segments: Z-scales the three variables, runs the elbow and silhouette checks, fits k = 6, profiles the clusters and tests other values of k.
# Data: Mall_Customers.csv (200 rows) in a data/ folder.

# In[1]
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler

# In[2]
sg = pd.read_csv(r"data/Mall_Customers.csv")
sg.info()
sg.head()

# In[3]
sg.corr().round(2)

# In[4]
cols = ['Age', 'Annual Income (k$)', 'Spending Score (1-100)']

scaler = StandardScaler()
sg_scaled = pd.DataFrame(scaler.fit_transform(sg[cols]), columns=cols)

print(sg_scaled.shape)
sg_scaled.describe().round(2)

# In[5]
from sklearn.cluster import KMeans

# In[6]
wcss = []
for k in range(1, 11):
    km = KMeans(n_clusters=k, random_state=24).fit(sg_scaled)
    wcss.append(km.inertia_)

print(wcss)

# In[7]
plt.plot(range(1,11),wcss, marker = "D")
plt.xlabel("K")
plt.ylabel ("WCSS")

# In[8]
from sklearn.metrics import silhouette_score

sil = []
for k in range(2, 11):
    km = KMeans(n_clusters=k, random_state=24).fit(sg_scaled)
    sil.append(silhouette_score(sg_scaled, km.labels_))

plt.plot(range(2, 11), sil, marker="o")
plt.xlabel("K")
plt.ylabel("Silhouette score")
plt.title("Silhouette score by number of clusters")
plt.show()

print([round(s, 3) for s in sil])

# In[9]
clust = KMeans(n_clusters=6, random_state=24)
labels = clust.fit_predict(sg_scaled)

print(pd.crosstab(index=labels, columns="count"))
sg[cols].groupby(labels).mean().round(1)

# In[10]
for k in [4, 5, 7]:
    km = KMeans(n_clusters=k, random_state=24)
    lab = km.fit_predict(sg_scaled)
    print("k =", k)
    print(pd.crosstab(index=lab, columns="count"))
    print(sg[cols].groupby(lab).mean().round(1))
    print()

# In[11]
counts = pd.crosstab(index=labels, columns="count")
counts["percent"] = (counts["count"] / counts["count"].sum() * 100).round(1)
counts

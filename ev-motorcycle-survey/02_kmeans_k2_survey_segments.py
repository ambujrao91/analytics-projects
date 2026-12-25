# EV motorcycle survey: k-means (k = 2) on four ordinal variables (willingness-to-pay band,
# minimum range needed, durability confidence, performance rating); cluster means, sizes,
# profiles and silhouette score.
# Input: EV_TwoWheelerResearch_.xlsx (sheet 'User Responses', n = 25)

import pandas as pd, numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

df = pd.read_excel('EV_TwoWheelerResearch_.xlsx', sheet_name='User Responses')

wtp_col = 'Without referring to any specific brand, what is the maximum on-road price you would be willing to pay for an electric motorbike that meets your needs?'
range_col = 'What is the minimum range per full charge you would need before an electric motorbike becomes a serious option for you?'
durability_col = 'Please indicate your level of agreement with each statement. [I am confident about battery durability over 4–5 years.]'
perf_col = 'Please indicate your level of agreement with each statement. [Riding performance (acceleration, top speed) is comparable to a petrol motorcycle in the same price range.]'
factor_col = 'Which single factor would most influence you to pay a higher price for an electric motorbike?'
age_col = 'Age group'

wtp_order = {'Below ₹1.5 lakh':1, '₹1.5 – 2 lakh':2, '₹2 – 2.8 lakh':3, '₹2.8 – 4 lakh':4, 'Above ₹4 lakh — price is not a constraint for the right product':5}
range_order = {'80 – 120 km':1, '120 – 150 km':2, '150 – 200 km':3, 'Above 200 km':4}
scale_map = {'Strongly Disagree':1,'Disagree':2,'Neutral':3,'Agree':4,'Strongly Agree':5}

df['wtp_ord'] = df[wtp_col].map(wtp_order)
df['range_ord'] = df[range_col].map(range_order)
df['durability_ord'] = df[durability_col].map(scale_map)
df['perf_ord'] = df[perf_col].map(scale_map)

features = ['wtp_ord','range_ord','durability_ord','perf_ord']
X = df[features].dropna()
print("n used for clustering:", len(X))

scaler = StandardScaler()
Xs = scaler.fit_transform(X)

km = KMeans(n_clusters=2, random_state=42, n_init=10)
labels = km.fit_predict(Xs)
X = X.copy()
X['cluster'] = labels

print(X.groupby('cluster')[features].mean().round(2))
print(X['cluster'].value_counts())

# Attach back factor/age/occupation to interpret clusters
df2 = df.loc[X.index].copy()
df2['cluster'] = labels
print("\nTop 'pay more' factor by cluster:")
print(df2.groupby('cluster')[factor_col].value_counts())
print("\nAge group by cluster:")
print(df2.groupby('cluster')[age_col].value_counts())

# silhouette
from sklearn.metrics import silhouette_score
sil = silhouette_score(Xs, labels)
print("\nSilhouette score:", round(sil,3))

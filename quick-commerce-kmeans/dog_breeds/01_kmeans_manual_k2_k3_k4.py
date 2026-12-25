# Dog breeds: K-means by hand for k = 2, 3, 4 on seven z-scaled attributes (farthest-point
# seeding, then assign / recompute rounds until no breed changes cluster). Reports sizes,
# within-cluster spread, between-cluster separation and centroids in original units.

# ---- Block 1: run manual k-means to convergence ----
import openpyxl
import pandas as pd
import numpy as np

wb = openpyxl.load_workbook('dogs_cleaned_v2.xlsx', data_only=True)
ws1 = wb['dogs_clean_file']
data1 = list(ws1.iter_rows(min_row=1, values_only=True))
df = pd.DataFrame(data1[1:], columns=data1[0]).dropna(subset=['Breed Name']).reset_index(drop=True)

zcols = ['Z Scaled Avg. Weight, kg','Z Scaled Adapts Well To Apartment Living','Z Scaled Amount Of Shedding',
         'Z Scaled Physical Needs','Z Scaled Energy Level','Z Scaled Exercise Needs','Z Scaled Potential For Playfulness']
X = df[zcols].values
names = df['Breed Name'].values
n = len(df)
print(n, X.shape)

def farthest_point_seeds(X, k, start_idx=0):
    seeds = [start_idx]
    for _ in range(k-1):
        dists = np.min([np.linalg.norm(X - X[s], axis=1) for s in seeds], axis=0)
        seeds.append(int(np.argmax(dists)))
    return seeds

def run_kmeans_manual(X, k, seed_idx, max_rounds=50):
    centroids = X[seed_idx].copy()
    history = []
    for rnd in range(1, max_rounds+1):
        dists = np.array([np.linalg.norm(X - c, axis=1) for c in centroids]).T  # n x k
        labels = np.argmin(dists, axis=1)
        new_centroids = np.array([X[labels==j].mean(axis=0) if (labels==j).any() else centroids[j] for j in range(k)])
        changed = not np.allclose(new_centroids, centroids, atol=1e-9)
        history.append((rnd, labels.copy(), centroids.copy()))
        centroids = new_centroids
        if rnd > 1 and np.array_equal(history[-1][1], history[-2][1]):
            break
    # final labels with final centroids
    dists = np.array([np.linalg.norm(X - c, axis=1) for c in centroids]).T
    final_labels = np.argmin(dists, axis=1)
    return centroids, final_labels, rnd

results = {}
for k in [2,3,4]:
    seed_idx = farthest_point_seeds(X, k, start_idx=np.where(names=='Shih Tzu')[0][0])
    centroids, labels, rounds_used = run_kmeans_manual(X, k, seed_idx)
    sizes = [int((labels==j).sum()) for j in range(k)]
    # within spread: avg distance of each point to its own centroid
    dists_to_own = np.linalg.norm(X - centroids[labels], axis=1)
    within_spread = dists_to_own.mean()
    # between separation: avg pairwise centroid distance
    pw = []
    for a in range(k):
        for b in range(a+1,k):
            pw.append(np.linalg.norm(centroids[a]-centroids[b]))
    between_sep = np.mean(pw)
    results[k] = dict(seed_breeds=[names[i] for i in seed_idx], centroids=centroids, labels=labels,
                       sizes=sizes, within_spread=within_spread, between_sep=between_sep, rounds=rounds_used)
    print(f"k={k}: seeds={[names[i] for i in seed_idx]}, rounds={rounds_used}, sizes={sizes}, "
          f"within={within_spread:.3f}, between_sep={between_sep:.3f}")

import pickle
with open('kmeans_results.pkl','wb') as f:
    pickle.dump({'results':results,'df':df,'zcols':zcols,'X':X,'names':names}, f)

# ---- Block 2: print converged centroid tables in original units ----
import pickle
import numpy as np
with open('kmeans_results.pkl','rb') as f:
    d = pickle.load(f)
results, df, zcols, X, names = d['results'], d['df'], d['zcols'], d['X'], d['names']

raw_cols = ['Avg. Weight, kg','Adapts Well To Apartment Living','Amount Of Shedding',
            'Physical Needs','Energy Level','Exercise Needs','Potential For Playfulness']

means = df[raw_cols].mean().values
stds = df[raw_cols].std(ddof=1).values

for k in [2,3,4]:
    r = results[k]
    print(f"\n=== k={k} (seeds: {r['seed_breeds']}, converged in {r['rounds']} rounds) ===")
    print("Sizes:", r['sizes'])
    for j in range(k):
        orig = r['centroids'][j] * stds + means
        print(f" Cluster {j+1} centroid (orig units):", dict(zip(raw_cols, np.round(orig,2))))
    print(f" within_spread={r['within_spread']:.3f}, between_sep={r['between_sep']:.3f}")

# Dog breeds: replays the K-means round by round and logs cluster sizes and how many breeds
# changed cluster each round (k = 2 and 3 converge in 7 rounds, k = 4 in 9).

import pickle
import numpy as np

with open('kmeans_results.pkl','rb') as f:
    d = pickle.load(f)
df, zcols, X, names = d['df'], d['zcols'], d['X'], d['names']

def farthest_point_seeds(X, k, start_idx=0):
    seeds = [start_idx]
    for _ in range(k-1):
        dists = np.min([np.linalg.norm(X - X[s], axis=1) for s in seeds], axis=0)
        seeds.append(int(np.argmax(dists)))
    return seeds

all_logs = {}
for k in [2,3,4]:
    seed_idx = farthest_point_seeds(X, k, start_idx=np.where(names=='Shih Tzu')[0][0])
    centroids = X[seed_idx].copy()
    log = []
    prev_labels = None
    for rnd in range(1, 15):
        dists = np.array([np.linalg.norm(X - c, axis=1) for c in centroids]).T
        labels = np.argmin(dists, axis=1)
        n_changed = len(labels) if prev_labels is None else int(np.sum(labels != prev_labels))
        sizes = [int((labels==j).sum()) for j in range(k)]
        log.append((rnd, sizes.copy(), n_changed))
        if prev_labels is not None and n_changed == 0:
            break
        centroids = np.array([X[labels==j].mean(axis=0) for j in range(k)])
        prev_labels = labels
    all_logs[k] = dict(seeds=[names[i] for i in seed_idx], log=log)

with open('convergence_logs.pkl','wb') as f:
    pickle.dump(all_logs, f)

for k, v in all_logs.items():
    print(f"k={k}, seeds={v['seeds']}")
    for rnd, sizes, changed in v['log']:
        print(f"  Round {rnd}: sizes={sizes}, changed={changed}")

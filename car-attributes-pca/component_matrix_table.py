# Car purchase attributes: Prints the unrotated component matrix with squared loadings and communalities.
# Data: None. The correlation matrix is typed into pca.py.

exec(open('pca.py').read().split('# Kaiser')[0])
load[:,1]*=-1
for i in range(n): print(f'X{i+1} {names[i]:18s} {load[i,0]:.3f} {load[i,1]:.3f} {load[i,0]**2:.3f} {load[i,1]**2:.3f} {(load[i]**2).sum():.3f}')
print((load**2).sum(0),(load**2).sum())

# Car purchase attributes: PCA on the 15 x 15 correlation matrix: eigenvalues, Kaiser rule, loadings, Varimax rotation and communalities.
# Data: None. The correlation matrix is typed into pca.py.

import numpy as np
names=["response","speed","energy efficiency","clean exhaust","maintenance","affordable","resell value","noiseless","spacious","technology","durability","design","brand","safety","size"]
L=[[1],[.77,1],[-.20,-.27,1],[-.19,-.21,.76,1],[-.17,-.18,.65,.58,1],[-.16,-.21,.61,.61,.82,1],[-.12,-.17,.55,.50,.73,.70,1],
[.58,.56,-.15,-.11,-.18,-.16,-.10,1],[-.16,-.22,.58,.58,.59,.63,.61,-.06,1],[.56,.60,-.10,-.16,-.17,-.17,-.19,.61,-.21,1],
[-.08,-.13,.59,.62,.61,.71,.57,-.07,.64,-.08,1],[.70,.72,-.13,-.10,-.17,-.22,-.21,.62,-.12,.74,-.10,1],
[.63,.64,-.14,-.12,-.16,-.17,-.19,.59,-.13,.76,-.03,.80,1],[.07,.07,.52,.49,.43,.38,.28,.04,.39,.16,.49,.16,.17,1],
[-.05,-.13,.38,.43,.31,.38,.37,-.06,.57,-.08,.52,-.09,-.04,.35,1]]
n=15;R=np.zeros((n,n))
for i,r in enumerate(L):
    for j,v in enumerate(r): R[i,j]=R[j,i]=v
w,V=np.linalg.eigh(R); idx=w.argsort()[::-1]; w=w[idx]; V=V[:,idx]
print("det",np.linalg.det(R),"min eig",w.min())
cum=0
for k,e in enumerate(w):
    cum+=e/n*100; print(k+1,round(e,3),round(e/n*100,2),round(cum,2))
k=(w>1).sum(); print("k",k)
load=V[:,:k]*np.sqrt(w[:k])
def varimax(P,gamma=1,q=50,tol=1e-8):
    p,k=P.shape;Rr=np.eye(k);d=0
    for _ in range(q):
        d_old=d;Lm=P@Rr
        u,s,vh=np.linalg.svd(P.T@(Lm**3-(gamma/p)*Lm@np.diag(np.diag(Lm.T@Lm))))
        Rr=u@vh;d=s.sum()
        if d_old and d/d_old<1+tol:break
    return P@Rr
# Kaiser normalized varimax
h=np.sqrt((load**2).sum(1));rot=varimax(load/h[:,None])*h[:,None]
ss=(rot**2).sum(0);print("rot ss",ss,ss/n*100)
for i in range(n):
    print(f"{names[i]:18s} comm={ (load[i]**2).sum():.3f} unrot={np.round(load[i],3)} rot={np.round(rot[i],3)}")

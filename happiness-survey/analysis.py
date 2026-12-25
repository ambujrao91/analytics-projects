# Happiness survey: Core module: one decision tree per outcome on the eight construct medians, split tests, leaf rules, permutation null R² and bootstrap stability.
# Data: The survey workbooks (Data-Cleaned.xlsx and the ANOVA and gender sheets) in a data/ folder.

import pandas as pd, numpy as np, math
from scipy import stats
from sklearn.tree import DecisionTreeRegressor
raw=pd.read_excel('data/Data-Cleaned.xlsx',header=None)
df=raw.iloc[3:].reset_index(drop=True)
V=list('ABCDEFGH')
X=df.iloc[:,0:8].astype(float); X.columns=V
Y=df.iloc[:,13:16].astype(float); Y.columns=['Q22','Q23','Q24']
N=len(X)
CN={'A':'Self-awareness','B':'Equanimity','C':'Non-attached action','D':'Dharma, values and purpose',
    'E':'Mastery of the mind','F':'Connection, compassion, service','G':'Nature and quality of happiness','H':'Response, treatment towards others'}
CQ={'A':'Q1, Q2','B':'Q3, Q4','C':'Q5, Q6','D':'Q7, Q8','E':'Q9, Q10','F':'Q11, Q12','G':'Q13, Q14','H':'Q15, Q16'}
QT={'Q22':'Overall, how happy would you say you are at present?','Q23':'How meaningful does your life feel at present?',
    'Q24':'How much control do you feel you have over your emotional state?'}
QS={'Q22':'Overall happiness','Q23':'Meaning in life','Q24':'Control over emotional state'}
up=lambda th: math.floor(th*2)/2+0.5
dn=lambda th: math.floor(th*2)/2
def g(v): return f'{v:g}'
def plain(path):
    lo={};hi={};order=[]
    for f,op,th in path:
        if f not in order: order.append(f)
        if op=='<=': hi[f]=min(hi.get(f,99),dn(th))
        else: lo[f]=max(lo.get(f,-99),up(th))
    out=[]
    for f in order:
        if f in lo and f in hi: out.append(f'{f} {g(lo[f])} to {g(hi[f])}' if lo[f]!=hi[f] else f'{f} = {g(lo[f])}')
        elif f in lo: out.append(f'{f} = 5' if lo[f]==5 else f'{f} ≥ {g(lo[f])}')
        else: out.append(f'{f} ≤ {g(hi[f])}')
    return ' and '.join(out) if out else 'All respondents'
LEAFTXT={'Q22':['Weak sense of purpose: least happy','Moderate purpose, less service-focused','Moderate purpose, highly service-focused',
                'Strong purpose, less mental mastery, moderate self-awareness','Strong purpose, less mental mastery, high self-awareness','Strong purpose and strong mastery of the mind: happiest'],
         'Q23':['Weak mastery of the mind, not calm: least meaning','Moderate mastery of the mind, not calm','Lower mental mastery, calm (D ≤ 3.5)','Lower mental mastery, calm (D ≥ 4)',
                'Strong mental mastery, less calm (C ≤ 3)','Strong mental mastery, less calm (C ≥ 3.5)','Strong mental mastery and calm (F ≤ 4.5)','Strong mental mastery and calm (F = 5)'],
         'Q24':['Low self-awareness: least control','Self-aware, mental mastery not strong (F ≤ 4.5)','Self-aware, mental mastery not strong (F = 5)',
                'Self-aware, strong mental mastery, purpose below 4.5','Self-aware, strong mental mastery and strong purpose: most control']}
res={}
rng=np.random.default_rng(0)
for q in Y:
    y=Y[q].values
    m=DecisionTreeRegressor(max_depth=3,min_samples_leaf=8,random_state=0).fit(X,y); t=m.tree_
    P=m.decision_path(X).toarray().astype(bool)
    leaves=[];paths={};nodepath={}
    def walk(n,path):
        nodepath[n]=path
        if t.children_left[n]==-1: leaves.append(n); paths[n]=path; return
        f=V[t.feature[n]];th=t.threshold[n]
        walk(t.children_left[n],path+[(f,'<=',th)]); walk(t.children_right[n],path+[(f,'>',th)])
    walk(0,[])
    lid={n:f'L{i+1}' for i,n in enumerate(leaves)}
    def leaves_under(n):
        if t.children_left[n]==-1: return [lid[n]]
        return leaves_under(t.children_left[n])+leaves_under(t.children_right[n])
    splits=[]
    for n in range(t.node_count):
        if t.children_left[n]==-1: continue
        f=V[t.feature[n]];th=t.threshold[n]; inn=P[:,n]; r=X[f].values>th
        a,b=y[inn&r],y[inn&~r]; u,p=stats.mannwhitneyu(a,b); z=stats.norm.isf(p/2); eff=z/np.sqrt(inn.sum())
        splits.append(dict(node=n,within=plain(nodepath[n]),var=f,threshold=th,question=f'{f}: {CN[f]} ≥ {g(up(th))}?',
            yes_leaves=leaves_under(t.children_right[n]),no_leaves=leaves_under(t.children_left[n]),
            n_yes=len(a),mean_yes=a.mean(),n_no=len(b),mean_no=b.mean(),diff=a.mean()-b.mean(),p=p,r=eff,sig=p<0.05,depth=len(nodepath[n])))
    leafrows=[]
    for i,n in enumerate(leaves):
        leafrows.append(dict(leaf=lid[n],rule=plain(paths[n]),n=int(t.n_node_samples[n]),mean=float(t.value[n][0][0]),
                             sd=float(y[m.apply(X)==n].std(ddof=1)),gap=float(t.value[n][0][0]-y.mean()),label=LEAFTXT[q][i]))
    # reading groups: merge sibling leaves under non-significant split
    groups={}
    for s in splits:
        if not s['sig'] and len(s['yes_leaves'])==1 and len(s['no_leaves'])==1:
            grp=s['no_leaves']+s['yes_leaves']
            for l in grp: groups[l]=grp
    for lr in leafrows:
        grp=groups.get(lr['leaf'],[lr['leaf']]); lr['group']=' + '.join(grp)
        idx=[leaves[int(l[1:])-1] for l in grp]; mask=np.isin(m.apply(X),idx)
        lr['group_n']=int(mask.sum()); lr['group_mean']=float(y[mask].mean()); lr['reliable']='Yes' if len(grp)==1 else 'Read together'
    leaves_assign=np.array([lid[n] for n in m.apply(X)])
    H,pk=stats.kruskal(*[y[m.apply(X)==n] for n in leaves])
    null=[]
    for _ in range(500):
        yp=rng.permutation(y); null.append(DecisionTreeRegressor(max_depth=3,min_samples_leaf=8,random_state=0).fit(X,yp).score(X,yp))
    null=np.array(null); r2=m.score(X,y)
    roots=[];imps=[]
    for _ in range(500):
        s=rng.integers(0,N,N); mb=DecisionTreeRegressor(max_depth=3,min_samples_leaf=8,random_state=0).fit(X.iloc[s],y[s])
        roots.append(V[mb.tree_.feature[0]]); imps.append(mb.feature_importances_)
    res[q]=dict(model=m,y=y,leaves=leaves,lid=lid,splits=splits,leafrows=leafrows,assign=leaves_assign,pred=m.predict(X),
        r2=r2,null=null,perm_p=(np.sum(null>=r2)+1)/(len(null)+1),kw_H=H,kw_p=pk,kw_eps=H/(N-1),
        r2_d1=DecisionTreeRegressor(max_depth=1,random_state=0).fit(X,y).score(X,y),
        r2_d2=DecisionTreeRegressor(max_depth=2,min_samples_leaf=8,random_state=0).fit(X,y).score(X,y),
        imp=dict(zip(V,m.feature_importances_)),boot_root=pd.Series(roots).value_counts(normalize=True).reindex(V).fillna(0).to_dict(),
        boot_imp=dict(zip(V,np.mean(imps,0))),mean=y.mean(),sd=y.std(ddof=1),
        spear={v:stats.spearmanr(X[v],y) for v in V})

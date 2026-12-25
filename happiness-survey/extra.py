# Happiness survey: Loads the ANOVA and gender data and defines Cohen's d, Hedges' g and related helpers.
# Data: The survey workbooks (Data-Cleaned.xlsx and the ANOVA and gender sheets) in a data/ folder.

import pandas as pd, numpy as np
from scipy import stats
s1=pd.read_excel('data/F_test_and_Tukey_HSD.xlsx',sheet_name='Sheet1',header=None)
d=s1.iloc[3:,[13,14,15,16,17]].copy(); d.columns=['Q22','Q23','Q24','Gen','Gender']; d=d.dropna(subset=['Q22'])
for c in ['Q22','Q23','Q24']: d[c]=d[c].astype(float)
d['G']=d.Gen.str.extract(r'^(Baby Boomer|Gen X|Gen Z|Millennial)')[0]
b1=pd.read_excel('data/Book1.xlsx',header=None)
BK={'Q22':(0,1),'Q23':(5,6),'Q24':(10,11)}
book={q:(b1.iloc[2:,a].dropna().astype(float).values,b1.iloc[2:,b].dropna().astype(float).values) for q,(a,b) in BK.items()}
GORD=['Baby Boomer','Gen X','Millennial','Gen Z']
an={}
for q in ['Q22','Q23','Q24']:
    sh=pd.read_excel('data/F_test_and_Tukey_HSD.xlsx',sheet_name=q,header=None)
    an[q]={'Baby Boomer':sh.iloc[1:,0].dropna().astype(float).values,'Gen X':sh.iloc[1:,1].dropna().astype(float).values,
           'Gen Z':sh.iloc[1:,2].dropna().astype(float).values,'Millennial':sh.iloc[1:,3].dropna().astype(float).values}
def cohen(a,b):  # b - a  (female - male)
    n1,n2=len(a),len(b); sp=np.sqrt(((n1-1)*a.var(ddof=1)+(n2-1)*b.var(ddof=1))/(n1+n2-2)); dd=(b.mean()-a.mean())/sp
    J=1-3/(4*(n1+n2)-9); se=np.sqrt((n1+n2)/(n1*n2)+dd**2/(2*(n1+n2)))
    return dict(n1=n1,n2=n2,m1=a.mean(),m2=b.mean(),s1=a.std(ddof=1),s2=b.std(ddof=1),sp=sp,d=dd,g=dd*J,lo=dd-1.96*se,hi=dd+1.96*se,se=se)
def ps(a,b): return (np.sum(a[:,None]>b[None,:])+0.5*np.sum(a[:,None]==b[None,:]))/(len(a)*len(b))
if __name__=='__main__':
    # consistency checks
    for q in book:
        m,f=book[q]; dm=d[d.Gender=='Male'][q].values; df_=d[d.Gender=='Female'][q].values
        print(q,'book matches sheet1:',sorted(m)==sorted(dm),sorted(f)==sorted(df_))
        c=cohen(m,f); w=stats.ttest_ind(f,m,equal_var=False)
        print(f"  M {c['m1']:.3f}({c['s1']:.3f}) F {c['m2']:.3f}({c['s2']:.3f}) d={c['d']:.3f} g={c['g']:.3f} CI[{c['lo']:.2f},{c['hi']:.2f}] welch t={w.statistic:.3f} p={w.pvalue:.4f} PS(F>M)={ps(f,m):.2f} U3={stats.norm.cdf(c['d']):.2f}")
        print(f"  4+ M {np.mean(m>=4):.0%} F {np.mean(f>=4):.0%} | <=2 M {np.mean(m<=2):.0%} F {np.mean(f<=2):.0%} | MWU p {stats.mannwhitneyu(f,m).pvalue:.4f}")
    print(pd.crosstab(d.G,d.Gender))
    print(d.groupby(['G','Gender']).Q23.agg(['mean','count']).round(2))
    for q in an:
        for gname in an[q]:
            ok=sorted(an[q][gname])==sorted(d[d.G==gname][q].values)
            if not ok: print('MISMATCH',q,gname)
        groups=[an[q][g] for g in GORD]; F,p=stats.f_oneway(*groups)
        allv=np.concatenate(groups); sst=((allv-allv.mean())**2).sum(); ssb=sum(len(x)*(x.mean()-allv.mean())**2 for x in groups)
        msw=(sst-ssb)/(len(allv)-4); eta=ssb/sst; om=(ssb-3*msw)/(sst+msw)
        kw=stats.kruskal(*groups); lev=stats.levene(*groups)
        print(q,f'F={F:.3f} p={p:.4f} eta2={eta:.3f} omega2={om:.3f} KW p={kw.pvalue:.4f} Levene p={lev.pvalue:.3f}')
        tk=stats.tukey_hsd(*groups); ci=tk.confidence_interval()
        for i in range(4):
            for j in range(i+1,4):
                a,b=groups[i],groups[j]; sp=np.sqrt(((len(a)-1)*a.var(ddof=1)+(len(b)-1)*b.var(ddof=1))/(len(a)+len(b)-2))
                print(f'   {GORD[i]} - {GORD[j]}: diff {a.mean()-b.mean():.2f} p {tk.pvalue[i,j]:.4f} CI [{ci.low[i,j]:.2f},{ci.high[i,j]:.2f}] d {(a.mean()-b.mean())/sp:.2f} PS {ps(a,b):.2f}')
        print('   4+:',{g:f'{np.mean(an[q][g]>=4):.0%}' for g in GORD},' <=2:',{g:f'{np.mean(an[q][g]<=2):.0%}' for g in GORD})

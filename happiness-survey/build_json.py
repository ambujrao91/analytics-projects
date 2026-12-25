# Happiness survey: Computes every reported number (trees, ANOVA, Tukey HSD, Welch t-test, effect sizes) into docdata.json.
# Data: The survey workbooks (Data-Cleaned.xlsx and the ANOVA and gender sheets) in a data/ folder.

import warnings;warnings.filterwarnings('ignore')
import json, numpy as np, pandas as pd
from analysis import res, CN, CQ, QT, V, X, Y
from extra import book, an, cohen, stats, d
def f(x,k=3): return f'{x:.{k}f}'
def pv(p): return '< 0.001' if p<0.001 else f'{p:.3f}'
out={}
out['key']=[[v,CN[v],CQ[v]] for v in V]
out['model']=[[f'{q}',QT[q],f(r['r2']),f(r['null'].mean()),f(np.percentile(r['null'],95)),f(r['perm_p']),f(r['kw_H'],2),pv(r['kw_p']),str(len(r['leaves']))] for q,r in res.items()]
out['dt']={}
for q,r in res.items():
    sp=[[str(s['node']),s['within'],f"{s['var']} ≥ {(np.floor(s['threshold']*2)/2+0.5):g}",f"{s['n_yes']}",f(s['mean_yes'],2),f"{s['n_no']}",f(s['mean_no'],2),f(s['diff'],2),pv(s['p']),f(s['r'],2),'Yes' if s['sig'] else 'No'] for s in r['splits']]
    lf=[[l['leaf'],l['rule'],str(l['n']),f(l['mean'],2),f(l['sd'],2)] for l in r['leafrows']]
    out['dt'][q]=dict(title=QT[q],splits=sp,leaves=lf,mean=f(r['mean'],2))
# ANOVA (Excel layout)
gens=['Baby Boomer','Gen X','Gen Z','Millennial']  # order as in source file
full={'Baby Boomer':'Baby Boomer (born 1946–1964)','Gen X':'Gen X (born 1965–1980)','Gen Z':'Gen Z (born 1997–2012)','Millennial':'Millennial (born 1981–1996)'}
out['anova']={}
for q in ['Q22','Q23','Q24']:
    gs=[an[q][g] for g in gens]; allv=np.concatenate(gs)
    sst=((allv-allv.mean())**2).sum(); ssb=sum(len(x)*(x.mean()-allv.mean())**2 for x in gs); ssw=sst-ssb
    F=(ssb/3)/(ssw/93); p=stats.f.sf(F,3,93); fc=stats.f.ppf(0.95,3,93)
    summ=[[full[g],str(len(x)),f'{x.sum():g}',f(x.mean(),4),f(x.var(ddof=1),4)] for g,x in zip(gens,gs)]
    tab=[['Between Groups',f(ssb,4),'3',f(ssb/3,4),f(F,4),f(p,5),f(fc,4)],['Within Groups',f(ssw,4),'93',f(ssw/93,4),'','',''],['Total',f(sst,4),'96','','','','']]
    order=['Baby Boomer','Gen X','Gen Z','Millennial']; short={'Baby Boomer':'Boomer','Gen X':'Gen X','Gen Z':'Gen Z','Millennial':'Millennial'}
    tk=stats.tukey_hsd(*[an[q][g] for g in order]); ci=tk.confidence_interval()
    tuk=[]
    for i in range(4):
        for j in range(i+1,4):
            a,b=an[q][order[i]],an[q][order[j]]
            tuk.append([f'{short[order[i]]} vs {short[order[j]]}',f(a.mean()-b.mean(),2),f(tk.pvalue[i,j],4),f'[{ci.low[i,j]:.2f}, {ci.high[i,j]:.2f}]','Yes' if tk.pvalue[i,j]<0.05 else 'No'])
    out['anova'][q]=dict(title=QT[q],summary=summ,table=tab,tukey=tuk,decision='F > F crit' if F>fc else 'F < F crit')
# t-tests (Excel layout from Book1)
out['ttest']={}; out['cohen']=[]
for q in ['Q22','Q23','Q24']:
    m,fm=book[q]; n1,n2=len(m),len(fm); v1,v2=m.var(ddof=1),fm.var(ddof=1)
    t=(m.mean()-fm.mean())/np.sqrt(v1/n1+v2/n2)
    df=(v1/n1+v2/n2)**2/((v1/n1)**2/(n1-1)+(v2/n2)**2/(n2-1)); dfr=int(round(df))
    p1=stats.t.sf(abs(t),dfr); p2=2*p1
    rows=[['Mean',f(m.mean(),4),f(fm.mean(),4)],['Variance',f(v1,4),f(v2,4)],['Observations',str(n1),str(n2)],['Hypothesized Mean Difference','0',''],
          ['df',str(dfr),''],['t Stat',f(t,4),''],['P(T<=t) one-tail',f(p1,4),''],['t Critical one-tail',f(stats.t.ppf(0.95,dfr),4),''],
          ['P(T<=t) two-tail',f(p2,4),''],['t Critical two-tail',f(stats.t.ppf(0.975,dfr),4),'']]
    out['ttest'][q]=dict(title=QT[q],rows=rows)
    c=cohen(m,fm)
    out['cohen'].append([q,f"{c['m1']:.2f}",f"{c['s1']:.2f}",f"{c['m2']:.2f}",f"{c['s2']:.2f}",f"{c['m2']-c['m1']:.2f}",f"{c['sp']:.2f}",f"{c['d']:.2f}",f"{c['g']:.2f}",f"[{c['lo']:.2f}, {c['hi']:.2f}]",f(p2,4)])
# appendix medians
new=pd.read_excel('data/Data-Cleaned_1.xlsx',header=None).iloc[3:].reset_index(drop=True)
N=new[list(range(8))+[13,14,15]].apply(pd.to_numeric); N.columns=list('ABCDEFGH')+['Q22','Q23','Q24']; N['Gender']=new[17].values
def med(sub): return [f'{x:g}' for x in sub[list('ABCDEFGH')+['Q22','Q23','Q24']].median()]
out['med']={'All':med(N),'Male':med(N[N.Gender=='Male']),'Female':med(N[N.Gender=='Female'])}
out['medheads']=['Median - self awareness (Q1,Q2)','Median - Equanimity (Q3,Q4)','Median - Non-attached action (Q5,Q6)','Median - Dharma, values and purpose (Q7,Q8)',
 'Median - Mastery of the mind (Q9,Q10)','Median - Connection, Compassion, Service (Q11,Q12)','Median - Nature and Quality of Happiness (Q13,Q14)','Median - Response, treatment towards others (Q15,Q16)']
json.dump(out,open('docdata.json','w'),ensure_ascii=False,indent=1)
print(out['med']); print(out['ttest']['Q23']['rows']); print(out['anova']['Q23']['table'])

# ================= additions: findings, F-test, extras =================
def p3(p): return '< 0.001' if p<0.001 else f'= {p:.3f}'
def p4(p): return '< 0.001' if p<0.001 else f'= {p:.4f}'
summ=[]; find={}
# Decision tree findings
for q,r in res.items():
    sp=r['splits']; sig=[s for s in sp if s['sig']]; ns=[s for s in sp if not s['sig']]
    root=sp[0]; lv=sorted(r['leafrows'],key=lambda l:l['mean'])
    up_=lambda th:np.floor(th*2)/2+0.5
    L=[f"Model fit: R2 = {r['r2']:.3f}; permutation test p {p3(r['perm_p'])} (mean R2 on shuffled data {r['null'].mean():.3f}, 95th percentile {np.percentile(r['null'],95):.3f}).",
       f"Terminal nodes differ: Kruskal-Wallis H = {r['kw_H']:.2f} across {len(r['leaves'])} nodes, p {p3(r['kw_p'])}.",
       f"First split: {root['var']} ({CN[root['var']]}) ≥ {up_(root['threshold']):g}; mean {root['mean_yes']:.2f} (n = {root['n_yes']}) vs {root['mean_no']:.2f} (n = {root['n_no']}), Mann-Whitney p {p3(root['p'])}.",
       f"{len(sig)} of {len(sp)} splits significant at p < 0.05"+(f"; not significant: "+'; '.join(f"node {s['node']} ({s['var']} ≥ {up_(s['threshold']):g}, p {p3(s['p'])})" for s in ns) if ns else " (all splits).")+('.' if ns else ''),
       f"Highest terminal node: {lv[-1]['leaf']} ({lv[-1]['rule']}), mean {lv[-1]['mean']:.2f}, n = {lv[-1]['n']}. Lowest: {lv[0]['leaf']} ({lv[0]['rule']}), mean {lv[0]['mean']:.2f}, n = {lv[0]['n']}.",
       "Spearman correlations significant at p < 0.05: "+', '.join(f"{v} (ρ = {r['spear'][v][0]:.2f}, p {p3(r['spear'][v][1])})" for v in V if r['spear'][v][1]<0.05)+'. Not significant: '+', '.join(f"{v} (ρ = {r['spear'][v][0]:.2f}, p {p3(r['spear'][v][1])})" for v in V if r['spear'][v][1]>=0.05)+'.']
    find[f'dt_{q}']=L
    summ.append(['Decision tree regression',q,f"R2 = {r['r2']:.3f} (permutation test)",p3(r['perm_p']).replace('= ',''),'Significant' if r['perm_p']<0.05 else 'Not significant'])
out['spear']=[[f'{v} {CN[v]}']+sum([[f"{res[q]['spear'][v][0]:.2f}",f"{res[q]['spear'][v][1]:.4f}"] for q in res],[]) for v in V]
# ANOVA extras + findings
out['anova_extra']=[]
for q in ['Q22','Q23','Q24']:
    gs=[an[q][g] for g in ['Baby Boomer','Gen X','Gen Z','Millennial']]; allv=np.concatenate(gs)
    sst=((allv-allv.mean())**2).sum(); ssb=sum(len(x)*(x.mean()-allv.mean())**2 for x in gs); msw=(sst-ssb)/93
    F=(ssb/3)/msw; p=stats.f.sf(F,3,93); eta=ssb/sst; om=(ssb-3*msw)/(sst+msw); lev=stats.levene(*gs).pvalue; kw=stats.kruskal(*gs)
    out['anova_extra'].append([q,f'{F:.3f}',f'{p:.5f}',f'{eta:.3f}',f'{om:.3f}',f'{lev:.3f}',f'{kw.statistic:.2f}',f'{kw.pvalue:.4f}'])
    tk=out['anova'][q]['tukey']
    L=[f"F(3, 93) = {F:.3f}, p {p4(p)} (F crit = {stats.f.ppf(0.95,3,93):.3f}); {'F > F crit, H0 of equal means rejected at α = 0.05' if p<0.05 else 'F < F crit, H0 of equal means not rejected at α = 0.05'}.",
       f"Effect size: η2 = {eta:.3f}, ω2 = {om:.3f}.",
       f"Assumption and robustness checks: Levene test for equal variances p = {lev:.3f}; Kruskal-Wallis H = {kw.statistic:.2f}, p {p4(kw.pvalue)}."]
    means=', '.join(f"{g} {an[q][g].mean():.2f}" for g in ['Baby Boomer','Gen X','Millennial','Gen Z'])
    L.insert(0,f"Group means: {means}.")
    if q!='Q24':
        s_=[t for t in tk if t[4]=='Yes']; n_=[t for t in tk if t[4]=='No']
        L.append("Tukey HSD significant pairs: "+'; '.join(f"{t[0]} (diff {t[1]}, p-adj = {t[2]}, 95% CI {t[3]})" for t in s_)+f". Remaining {len(n_)} pairs not significant (p-adj ≥ {min(float(t[2]) for t in n_):.3f}).")
        for t in s_: summ.append(['Tukey HSD',q,f"{t[0]}: diff {t[1]}",t[2],'Significant'])
    else:
        L.append('Tukey HSD not run because the F-test is not significant.')
    find[f'an_{q}']=L
    summ.insert(len([x for x in summ if x[0]=='Decision tree regression'])+len([x for x in summ if x[0]=='One-way ANOVA (generation)']),['One-way ANOVA (generation)',q,f"F(3, 93) = {F:.3f}",f'{p:.4f}' if p>=0.001 else f'{p:.5f}','Significant' if p<0.05 else 'Not significant'])
# F-test two-sample for variances (Excel layout)
out['ftest']={}
for q in ['Q22','Q23','Q24']:
    m,fm=book[q]; v1,v2=m.var(ddof=1),fm.var(ddof=1); F=v1/v2; d1,d2=len(m)-1,len(fm)-1
    p1=stats.f.sf(F,d1,d2) if F>1 else stats.f.cdf(F,d1,d2); fc=stats.f.ppf(0.95,d1,d2) if F>1 else stats.f.ppf(0.05,d1,d2)
    out['ftest'][q]=dict(title=QT[q],rows=[['Mean',f'{m.mean():.4f}',f'{fm.mean():.4f}'],['Variance',f'{v1:.4f}',f'{v2:.4f}'],['Observations',str(len(m)),str(len(fm))],['df',str(d1),str(d2)],
        ['F',f'{F:.4f}',''],['P(F<=f) one-tail',f'{p1:.4f}',''],['F Critical one-tail',f'{fc:.4f}','']],F=F,p1=p1,fc=fc)
    summ.append(['F-test for variances (male vs female)',q,f"F({d1}, {d2}) = {F:.3f}",f'{p1:.4f} (one-tail)','Not significant' if p1>=0.05 else 'Significant'])
find['ftest']=[f"{q}: F({len(book[q][0])-1}, {len(book[q][1])-1}) = {out['ftest'][q]['F']:.3f}, one-tail p = {out['ftest'][q]['p1']:.4f}, F crit = {out['ftest'][q]['fc']:.4f}; {'F < F crit, variances not significantly different' if out['ftest'][q]['F']<out['ftest'][q]['fc'] else 'F > F crit, variances differ'}." for q in ['Q22','Q23','Q24']]
# t-test findings
tf=[]
for q in ['Q22','Q23','Q24']:
    rows=dict((r[0],r[1]) for r in out['ttest'][q]['rows']); mm=out['ttest'][q]['rows'][0]
    p2=float(rows['P(T<=t) two-tail'])
    tf.append(f"{q}: male mean {mm[1]}, female mean {mm[2]}; t({rows['df']}) = {rows['t Stat']}, two-tail p = {rows['P(T<=t) two-tail']} (one-tail p = {rows['P(T<=t) one-tail']}); {'|t| > t crit, H0 of equal means rejected at α = 0.05' if p2<0.05 else '|t| < t crit, H0 of equal means not rejected at α = 0.05'}.")
    summ.append(['Two-sample t-test (male vs female)',q,f"t({rows['df']}) = {rows['t Stat']}",rows['P(T<=t) two-tail']+' (two-tail)','Significant' if p2<0.05 else 'Not significant'])
find['ttest']=tf
cf=[]
for row in out['cohen']:
    d_=float(row[7]); size='negligible' if abs(d_)<0.2 else 'small' if abs(d_)<0.5 else 'medium' if abs(d_)<0.8 else 'large'
    cf.append(f"{row[0]}: Cohen’s d = {row[7]} (Hedges’ g = {row[8]}), 95% CI {row[9]}; {size} by Cohen’s benchmarks.")
    summ.append(["Cohen’s d (female − male)",row[0],f"d = {row[7]}, 95% CI {row[9]}",'n/a',size.capitalize()])
find['cohen']=cf
# Q23 by generation and gender
gens4=['Baby Boomer','Gen X','Millennial','Gen Z']; gg=[]
for g in gens4:
    sub=d[d.G==g]; a,b_=sub[sub.Gender=='Male'].Q23.values,sub[sub.Gender=='Female'].Q23.values; c=cohen(a,b_)
    gg.append([g,str(len(a)),f'{a.mean():.2f}',str(len(b_)),f'{b_.mean():.2f}',f'{b_.mean()-a.mean():.2f}',f"{c['d']:.2f}",f"{stats.ttest_ind(b_,a,equal_var=False).pvalue:.4f}"])
y=d.Q23.values; Xm=np.column_stack([np.ones(len(d)),(d.Gender=='Female').astype(float)]+[(d.G==g).astype(float) for g in ['Gen X','Gen Z','Millennial']])
bb=np.linalg.lstsq(Xm,y,rcond=None)[0]; rss=((y-Xm@bb)**2).sum(); X0=np.delete(Xm,1,1); rss0=((y-X0@np.linalg.lstsq(X0,y,rcond=None)[0])**2).sum()
Fa=(rss0-rss)/(rss/(len(y)-5)); pa=stats.f.sf(Fa,1,len(y)-5)
out['gg']=gg; out['adj']=[f'{bb[1]:.3f}',f'{Fa:.2f}',f'{pa:.4f}']
find['gg']=[f"Within-generation gender gaps on Q23 (female − male): "+'; '.join(f"{r[0]} {r[5]} (d = {r[6]}, Welch p = {r[7]})" for r in gg)+'.',
            f"Gender effect on Q23 adjusted for generation (OLS with generation dummies): {bb[1]:.3f}, F(1, 92) = {Fa:.2f}, p = {pa:.4f}."]
out['summary']=summ; out['find']=find
json.dump(out,open('docdata.json','w'),ensure_ascii=False,indent=1)
for k,v in find.items(): print(k); [print('  ',x) for x in v]
print(len(summ))
order=['Decision tree regression','One-way ANOVA (generation)','Tukey HSD','F-test for variances (male vs female)','Two-sample t-test (male vs female)',"Cohen’s d (female − male)"]
out['summary']=sorted(summ,key=lambda r:(order.index(r[0]),r[1]))
json.dump(out,open('docdata.json','w'),ensure_ascii=False,indent=1)
for r in out['summary']: print(r)

# Happiness survey: Recomputes the ANOVA and t-test tables in the layout of Excel's Analysis ToolPak.
# Data: The survey workbooks (Data-Cleaned.xlsx and the ANOVA and gender sheets) in a data/ folder.

import json, numpy as np
from extra import an, book, stats
def xg(v):
    if isinstance(v,(int,np.integer)) or float(v).is_integer(): return str(int(round(v)))
    a=abs(v); dec=5 if a>=10 else 6
    s=f'{v:.{dec}f}'.rstrip('0').rstrip('.')
    return s
full={'Baby Boomer':'Baby Boomer (born 1946–1964)','Gen X':'Gen X (born 1965–1980)','Gen Z':'Gen Z (born 1997–2012)','Millennial':'Millennial (born 1981–1996)'}
order=['Baby Boomer','Gen X','Gen Z','Millennial']; short={'Baby Boomer':'Boomer','Gen X':'Gen X','Gen Z':'Gen Z','Millennial':'Millennial'}
D=json.load(open('docdata.json'))
X={}
for q in ['Q22','Q23','Q24']:
    gs=[an[q][g] for g in order]; allv=np.concatenate(gs)
    sst=((allv-allv.mean())**2).sum(); ssb=sum(len(x)*(x.mean()-allv.mean())**2 for x in gs); ssw=sst-ssb
    F=(ssb/3)/(ssw/93); p=stats.f.sf(F,3,93); fc=stats.f.ppf(0.95,3,93)
    summ=[[full[g],str(len(x)),xg(x.sum()),xg(x.mean()),xg(x.var(ddof=1))] for g,x in zip(order,gs)]
    anova=[['Between Groups',xg(ssb),'3',xg(ssb/3),xg(F),xg(p),xg(fc)],['Within Groups',xg(ssw),'93',xg(ssw/93),'','',''],['','','','','','',''],['Total',xg(sst),'96','','','','']]
    tk=stats.tukey_hsd(*gs); ci=tk.confidence_interval(); tuk=[]
    for i in range(4):
        for j in range(i+1,4):
            a,b=gs[i],gs[j]; pa=tk.pvalue[i,j]
            tuk.append([f'{short[order[i]]} – {short[order[j]]}',f'{a.mean()-b.mean():.2f}'.rstrip('0').rstrip('.') if False else xg(round(a.mean()-b.mean(),2)),
                        (f'{pa:.4f}' if pa<0.01 else f'{pa:.3f}'),f'[{ci.low[i,j]:.2f}, {ci.high[i,j]:.2f}]','Yes' if pa<0.05 else 'No'])
    X[q]=dict(summary=summ,anova=anova,tukey=tuk,decision=('F value > F crit','We reject H0 (accept H1)') if F>fc else ('F value < F crit','We fail to reject H0'))
T={}
for q in ['Q22','Q23','Q24']:
    m,f=book[q]; n1,n2=len(m),len(f); v1,v2=m.var(ddof=1),f.var(ddof=1)
    t=(m.mean()-f.mean())/np.sqrt(v1/n1+v2/n2); df=(v1/n1+v2/n2)**2/((v1/n1)**2/(n1-1)+(v2/n2)**2/(n2-1)); dfr=int(round(df))
    p1=stats.t.sf(abs(t),dfr)
    T[q]=[['Mean',xg(m.mean()),xg(f.mean())],['Variance',xg(v1),xg(v2)],['Observations',str(n1),str(n2)],['Hypothesized Mean Difference','0',''],['df',str(dfr),''],
          ['t Stat',xg(t),''],['P(T<=t) one-tail',xg(p1),''],['t Critical one-tail',xg(stats.t.ppf(0.95,dfr)),''],['P(T<=t) two-tail',xg(2*p1),''],['t Critical two-tail',xg(stats.t.ppf(0.975,dfr)),'']]
D['xl_anova']=X; D['xl_t']=T
json.dump(D,open('docdata.json','w'),ensure_ascii=False,indent=1)
print(X['Q22']['summary'],X['Q22']['anova'],X['Q22']['tukey'],T['Q23'],sep='\n')

# Happiness survey: Draws the three decision tree diagrams.
# Data: The survey workbooks (Data-Cleaned.xlsx and the ANOVA and gender sheets) in a data/ folder.

import warnings;warnings.filterwarnings('ignore')
from analysis import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib import colors
from matplotlib.backends.backend_pdf import PdfPages
cmap=plt.get_cmap('RdYlGn'); norm=colors.Normalize(2.2,4.9)
SHORT={'A':'Self-awareness (A)','B':'Equanimity / calm (B)','C':'Non-attached action (C)','D':'Dharma, values &\npurpose (D)','E':'Mastery of the mind (E)','F':'Connection, compassion,\nservice (F)'}
LBL={'Q22':['Weak purpose:\nleast happy','Moderate purpose,\nless service-focused','Moderate purpose,\nhighly service-\nfocused',
            'Strong purpose,\nless mental mastery,\nmoderate self-\nawareness','Strong purpose,\nless mental mastery,\nhigh self-awareness','Strong purpose and\nmastery of the mind:\nhappiest'],
     'Q23':['Weak mental\nmastery, not calm:\nleast meaning','Moderate mental\nmastery, not calm','Lower mental\nmastery, calm','Lower mental\nmastery, calm',
            'Strong mental\nmastery, less calm','Strong mental\nmastery, less calm','Strong mental\nmastery and calm','Strong mental\nmastery and calm'],
     'Q24':['Low self-\nawareness:\nleast control','Self-aware,\nmental mastery\nnot strong','Self-aware,\nmental mastery\nnot strong',
            'Self-aware, strong\nmental mastery,\npurpose below 4.5','Self-aware, strong\nmental mastery and\npurpose: most control']}
def draw(q,fn):
    r=res[q]; m=r['model']; t=m.tree_
    pos={};depth={};order=[]
    def lay(n,d):
        depth[n]=d
        if t.children_left[n]==-1: pos[n]=len(order); order.append(n); return
        lay(t.children_left[n],d+1); lay(t.children_right[n],d+1); pos[n]=(pos[t.children_left[n]]+pos[t.children_right[n]])/2
    lay(0,0); L=len(order)
    sig={s['node']:s for s in r['splits']}
    fig=plt.figure(figsize=(11.69,8.27)); ax=fig.add_axes([0.02,0.12,0.96,0.76]); ax.axis('off')
    xs=lambda n:0.06+0.88*pos[n]/(L-1); ys=lambda n:0.93-depth[n]*0.29
    fs=8.6 if L<=6 else 8.0
    for n,s in sig.items():
        for ch,lab in [(t.children_left[n],'No'),(t.children_right[n],'Yes')]:
            ok=s['sig']
            ax.plot([xs(n),xs(ch)],[ys(n),ys(ch)],color='#2b2b2b' if ok else '#b0b0b0',ls='-' if ok else (0,(4,3)),lw=1.4 if ok else 1.0,zorder=1)
            ax.text(xs(n)*0.45+xs(ch)*0.55,ys(n)*0.45+ys(ch)*0.55,lab,ha='center',va='center',fontsize=8.5,fontweight='bold',
                    color='#1F3864' if ok else '#9a9a9a',bbox=dict(fc='white',ec='none',pad=1.2),zorder=2)
    for n,s in sig.items():
        p=s['p']; pt='p < 0.001' if p<0.001 else f'p = {p:.3f}'
        txt=f"{SHORT[s['var']]}\nscore {g(up(s['threshold']))} or above?\n{int(t.n_node_samples[n])} people | avg {t.value[n][0][0]:.2f}\nsplit {pt}"+('' if s['sig'] else '\nnot significant')
        ax.text(xs(n),ys(n),txt,ha='center',va='center',fontsize=fs,zorder=3,linespacing=1.25,
                bbox=dict(boxstyle='round,pad=0.45',fc='#EEF2F8' if s['sig'] else '#F6F6F6',ec='#1F3864' if s['sig'] else '#B5B5B5',lw=1.2))
    for i,n in enumerate(order):
        lr=r['leafrows'][i]; mean=lr['mean']
        yv=r['y']; lf=r['model'].apply(X); pl=stats.mannwhitneyu(yv[lf==n],yv[lf!=n]).pvalue
        plt_='p < 0.001' if pl<0.001 else f'p = {pl:.3f}'
        txt=f"{lr['leaf']}   avg {mean:.2f}\n{lr['n']} people ({lr['gap']:+.2f})\n{plt_} vs rest\n"+LBL[q][i]
        ax.text(xs(n),ys(n),txt,ha='center',va='top' if depth[n]==3 else 'center',fontsize=fs,zorder=3,linespacing=1.25,
                bbox=dict(boxstyle='round,pad=0.45',fc=colors.to_hex(cmap(norm(mean))),ec='#333333',lw=0.9,alpha=0.92))
    ax.set_xlim(0,1); ax.set_ylim(-0.08,1.0)
    fig.text(0.02,0.955,f"{q}: {QT[q]}",fontsize=14,fontweight='bold',color='#1F3864')
    fig.text(0.02,0.922,f"Outcome {QS[q].lower()}  |  overall average {r['mean']:.2f} on a 1 to 5 scale  |  97 respondents  |  depth 3, min 8 per group  |  R2 = {r['r2']:.2f} (chance level about {r['null'].mean():.2f})",
             fontsize=9,color='#444')
    fig.text(0.02,0.055,"How to read: start at the top box and answer each question. Yes goes right, No goes left. End boxes (L1, L2, ...) show the group's average score and its gap from the overall average.\n"
             "Colour runs from red (low) to green (high). Solid lines and blue-bordered boxes are statistically significant splits (Mann-Whitney, p < 0.05). Dashed grey lines are not significant:\n"
             "read the two groups under them together. End-box p-value: that group vs all other respondents (Mann-Whitney). Scores move in steps of 0.5.",fontsize=8,color='#333',linespacing=1.4)
    fig.savefig(fn,dpi=300); plt.close(fig)
for q in res: draw(q,f'orig_tree_{q}.png')

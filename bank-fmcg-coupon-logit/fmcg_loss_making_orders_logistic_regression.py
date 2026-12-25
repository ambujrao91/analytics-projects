# FMCG loss-making orders: logistic regression.
# 1) statsmodels Logit on the full data: coefficients, p-values, odds ratios, pseudo R2.
# 2) LogisticRegression on a stratified 75/25 split with standardised inputs, AUC,
#    threshold table 0.150 to 0.500 (0.275 adopted) and standardised-coefficient importance.
# 3) Report figures: threshold trade-off, confusion matrix, ROC, loss rate by discount band.
# Input: data/fmcg_india_data.xlsx, sheet FMCG_Transaction_Data (3,200 orders, a modelled
# dataset in the layout of the Kaggle Indian Store Data file).

# =====================================================================
# Part 1: statsmodels Logit on full data (interpretable equation)
# =====================================================================
import pandas as pd, numpy as np, json
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, roc_auc_score
import statsmodels.api as sm

np.random.seed(42)
df = pd.read_excel('data/fmcg_india_data.xlsx', sheet_name='FMCG_Transaction_Data')

# Build dummies matching the report's reference categories
df['Region_South']=(df['Region']=='South').astype(int)
df['Region_East']=(df['Region']=='East').astype(int)
df['Region_West']=(df['Region']=='West').astype(int)
df['CityTier_Tier2']=(df['City_Tier']=='Tier 2').astype(int)
df['CityTier_Village']=(df['City_Tier']=='Village').astype(int)
df['Segment_Corporate']=(df['Customer_Segment']=='Corporate').astype(int)
df['Category_Household']=(df['Product_Category']=='Household').astype(int)
df['Category_FastFood']=(df['Product_Category']=='Fast Food').astype(int)
df['Ship_SecondClass']=(df['Ship_Mode']=='Second Class').astype(int)
df['Ship_FirstClass']=(df['Ship_Mode']=='First Class').astype(int)
df['Ship_SameDay']=(df['Ship_Mode']=='Same Day').astype(int)

feats=['Discount_Percent','Quantity','Region_South','Region_East','Region_West',
       'CityTier_Tier2','CityTier_Village','Segment_Corporate','Category_Household',
       'Category_FastFood','Ship_SecondClass','Ship_FirstClass','Ship_SameDay']
y=df['Loss_Making_Order']
X=df[feats]

# ---- statsmodels on full data (interpretable equation) ----
Xsm=sm.add_constant(X.astype(float))
m=sm.Logit(y.values, Xsm).fit(disp=0)
print("n =", len(y), "Pseudo R2:", round(m.prsquared,3), "LL:", round(m.llf,2))
print("LLR p:", m.llr_pvalue)
res=pd.DataFrame({'coef':m.params.round(3),'se':m.bse.round(3),'p':m.pvalues.round(4),'OR':np.exp(m.params).round(3)})
print(res.to_string())
json.dump({'coef':m.params.round(3).to_dict(),'se':m.bse.round(3).to_dict(),
           'p':m.pvalues.round(4).to_dict(),'OR':np.exp(m.params).round(3).to_dict(),
           'prsq':round(m.prsquared,3),'ll':round(m.llf,2),'n':len(y)}, open('fmcg_sm.json','w'), indent=2)

# =====================================================================
# Part 2: sklearn classifier with threshold tuning
# =====================================================================
import pandas as pd, numpy as np, json
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, roc_auc_score

np.random.seed(42)
df = pd.read_excel('data/fmcg_india_data.xlsx', sheet_name='FMCG_Transaction_Data')
for col,cond in [('Region_South',df['Region']=='South'),('Region_East',df['Region']=='East'),
    ('Region_West',df['Region']=='West'),('CityTier_Tier2',df['City_Tier']=='Tier 2'),
    ('CityTier_Village',df['City_Tier']=='Village'),('Segment_Corporate',df['Customer_Segment']=='Corporate'),
    ('Category_Household',df['Product_Category']=='Household'),('Category_FastFood',df['Product_Category']=='Fast Food'),
    ('Ship_SecondClass',df['Ship_Mode']=='Second Class'),('Ship_FirstClass',df['Ship_Mode']=='First Class'),
    ('Ship_SameDay',df['Ship_Mode']=='Same Day')]:
    df[col]=cond.astype(int)
feats=['Discount_Percent','Quantity','Region_South','Region_East','Region_West','CityTier_Tier2',
       'CityTier_Village','Segment_Corporate','Category_Household','Category_FastFood',
       'Ship_SecondClass','Ship_FirstClass','Ship_SameDay']
X=df[feats]; y=df['Loss_Making_Order']

Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=0.25,stratify=y,random_state=42)
print("Train:",len(ytr),"Test:",len(yte))
sc=StandardScaler(); Xtr_s=sc.fit_transform(Xtr); Xte_s=sc.transform(Xte)
clf=LogisticRegression(max_iter=1000); clf.fit(Xtr_s,ytr)
proba=clf.predict_proba(Xte_s)[:,1]
auc=roc_auc_score(yte,proba)
print("AUC:",round(auc,3))

def stats(t):
    p=(proba>=t).astype(int); tn,fp,fn,tp=confusion_matrix(yte,p).ravel()
    se=tp/(tp+fn); sp=tn/(tn+fp); acc=(tp+tn)/len(yte); pr=tp/(tp+fp) if tp+fp else 0
    return dict(t=t,sens=round(se,3),spec=round(sp,3),acc=round(acc,3),prec=round(pr,3),tn=int(tn),fp=int(fp),fn=int(fn),tp=int(tp))

print("\nThreshold table:")
rows=[]
for t in [0.150,0.225,0.275,0.350,0.500]:
    s=stats(t); rows.append(s)
    print(f"  {t:.3f}  sens={s['sens']:.3f} spec={s['spec']:.3f} acc={s['acc']:.3f} prec={s['prec']:.3f}  TN={s['tn']} FP={s['fp']} FN={s['fn']} TP={s['tp']}")

# standardized coef importance
imp=pd.Series(clf.coef_[0],index=feats).sort_values(key=abs,ascending=False)
print("\nStandardized importance:")
print(imp.round(3).to_string())

adopted=stats(0.275)
base_rate=float(y.mean())
json.dump({'rows':rows,'auc':round(auc,3),'adopted':adopted,'base_rate':round(base_rate,3),
           'n_train':len(ytr),'n_test':len(yte),
           'importance':[(k,round(v,3)) for k,v in imp.items()]}, open('fmcg_ml.json','w'), indent=2)
print("\nsaved. base loss rate:", round(base_rate,3))

# =====================================================================
# Part 3: the five report figures
# =====================================================================
import pandas as pd, numpy as np, json
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, roc_curve, roc_auc_score
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

BLUE='#2E74B5'; RED='#C00000'; GREY='#999999'
np.random.seed(42)
df = pd.read_excel('data/fmcg_india_data.xlsx', sheet_name='FMCG_Transaction_Data')
for col,cond in [('Region_South',df['Region']=='South'),('Region_East',df['Region']=='East'),
    ('Region_West',df['Region']=='West'),('CityTier_Tier2',df['City_Tier']=='Tier 2'),
    ('CityTier_Village',df['City_Tier']=='Village'),('Segment_Corporate',df['Customer_Segment']=='Corporate'),
    ('Category_Household',df['Product_Category']=='Household'),('Category_FastFood',df['Product_Category']=='Fast Food'),
    ('Ship_SecondClass',df['Ship_Mode']=='Second Class'),('Ship_FirstClass',df['Ship_Mode']=='First Class'),
    ('Ship_SameDay',df['Ship_Mode']=='Same Day')]:
    df[col]=cond.astype(int)
feats=['Discount_Percent','Quantity','Region_South','Region_East','Region_West','CityTier_Tier2',
       'CityTier_Village','Segment_Corporate','Category_Household','Category_FastFood',
       'Ship_SecondClass','Ship_FirstClass','Ship_SameDay']
X=df[feats]; y=df['Loss_Making_Order']
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=0.25,stratify=y,random_state=42)
sc=StandardScaler(); Xtr_s=sc.fit_transform(Xtr); Xte_s=sc.transform(Xte)
clf=LogisticRegression(max_iter=1000); clf.fit(Xtr_s,ytr)
proba=clf.predict_proba(Xte_s)[:,1]

# --- Fig 1: threshold trade-off ---
ts=np.linspace(0.1,0.6,60); sens=[]; spec=[]
for t in ts:
    p=(proba>=t).astype(int); tn,fp,fn,tp=confusion_matrix(yte,p).ravel()
    sens.append(tp/(tp+fn)); spec.append(tn/(tn+fp))
fig,ax=plt.subplots(figsize=(6.4,4.4))
ax.plot(ts,sens,color=BLUE,lw=2.2,label='Sensitivity (catch loss orders)')
ax.plot(ts,spec,color='#E8A33D',lw=2.2,label='Specificity (clear good orders)')
ax.axvline(0.275,color=RED,ls='--',lw=1.5)
ax.annotate('Adopted\n0.275',(0.275,0.15),color=RED,fontsize=9,ha='center',fontweight='bold')
ax.set_xlabel('Classification threshold'); ax.set_ylabel('Rate')
ax.set_title('Sensitivity vs Specificity by Threshold',fontweight='bold',color=BLUE,fontsize=12)
ax.legend(loc='center right',fontsize=9); ax.grid(alpha=0.3)
plt.tight_layout(); plt.savefig('fig1_threshold.png',dpi=150,bbox_inches='tight'); plt.close()

# --- Fig 2: confusion matrix at 0.275 ---
p=(proba>=0.275).astype(int); cm=confusion_matrix(yte,p)
fig,ax=plt.subplots(figsize=(4.6,4.2))
im=ax.imshow(cm,cmap='Blues')
labels=[['TN\n296','FP\n231'],['FN\n72','TP\n201']]
for i in range(2):
    for j in range(2):
        val=cm[i,j]
        ax.text(j,i,f'{labels[i][j]}',ha='center',va='center',fontsize=13,fontweight='bold',
                color='white' if val>250 else '#1a1a1a')
ax.set_xticks([0,1]); ax.set_xticklabels(['Pred: Profitable','Pred: Loss'])
ax.set_yticks([0,1]); ax.set_yticklabels(['Actual: Profitable','Actual: Loss'])
ax.set_title('Confusion Matrix (test n=800, cutoff 0.275)',fontweight='bold',color=BLUE,fontsize=11)
plt.tight_layout(); plt.savefig('fig2_confusion.png',dpi=150,bbox_inches='tight'); plt.close()

# --- Fig 3: ROC ---
fpr,tpr,_=roc_curve(yte,proba); auc=roc_auc_score(yte,proba)
fig,ax=plt.subplots(figsize=(5.4,4.6))
ax.plot(fpr,tpr,color=BLUE,lw=2.2,label=f'Model (AUC={auc:.2f})')
ax.plot([0,1],[0,1],'--',color=GREY,label='Random (AUC=0.50)')
p275=(proba>=0.275).astype(int); tn,fp,fn,tp=confusion_matrix(yte,p275).ravel()
ax.plot(fp/(fp+tn),tp/(tp+fn),'o',color=RED,ms=8,zorder=5)
ax.annotate('  adopted 0.275',(fp/(fp+tn),tp/(tp+fn)),color=RED,fontsize=9,va='center')
ax.set_xlabel('False Positive Rate (1 - Specificity)'); ax.set_ylabel('True Positive Rate (Sensitivity)')
ax.set_title('ROC Curve',fontweight='bold',color=BLUE,fontsize=12)
ax.legend(loc='lower right'); ax.grid(alpha=0.3)
plt.tight_layout(); plt.savefig('fig3_roc.png',dpi=150,bbox_inches='tight'); plt.close()

# --- Fig 4: loss rate by discount band ---
df['band']=pd.cut(df['Discount_Percent'],[0,10,20,30,40,50],labels=['0-10','10-20','20-30','30-40','40-50'])
rates=df.groupby('band',observed=True)['Loss_Making_Order'].mean()
fig,ax=plt.subplots(figsize=(6.0,4.0))
bars=ax.bar(range(len(rates)),rates.values,color=BLUE,width=0.6)
for i,v in enumerate(rates.values):
    ax.text(i,v+0.01,f'{v:.0%}',ha='center',fontsize=10,fontweight='bold')
ax.axvspan(2.5,4.5,alpha=0.08,color=RED)
ax.set_xticks(range(len(rates))); ax.set_xticklabels(rates.index)
ax.set_xlabel('Discount band (%)'); ax.set_ylabel('Share of orders that lose money')
ax.set_title('Loss Rate Climbs Sharply Beyond 30% Discount',fontweight='bold',color=BLUE,fontsize=11)
ax.set_ylim(0,0.75); ax.grid(alpha=0.3,axis='y')
plt.tight_layout(); plt.savefig('fig4_discount.png',dpi=150,bbox_inches='tight'); plt.close()

# --- Fig 5: standardized importance ---
imp=pd.Series(clf.coef_[0],index=feats).sort_values()
imp=imp[imp.abs()>0.05]
fig,ax=plt.subplots(figsize=(6.6,4.4))
colors=[RED if v>0 else BLUE for v in imp.values]
ax.barh(range(len(imp)),imp.values,color=colors)
ax.set_yticks(range(len(imp))); ax.set_yticklabels([i.replace('_',' ') for i in imp.index],fontsize=9)
ax.axvline(0,color='#333',lw=0.8)
ax.set_xlabel('Standardized coefficient (red = raises loss risk, blue = lowers)')
ax.set_title('What Drives Loss-Making Orders',fontweight='bold',color=BLUE,fontsize=12)
ax.grid(alpha=0.3,axis='x')
plt.tight_layout(); plt.savefig('fig5_importance.png',dpi=150,bbox_inches='tight'); plt.close()

print("All 5 figures saved. AUC =",round(auc,3))

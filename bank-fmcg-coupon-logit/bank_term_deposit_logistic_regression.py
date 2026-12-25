# Bank term deposit subscription (UCI Bank Marketing, 4,119 customers): logistic regression.
# 1) Class-weighted LogisticRegression on 52 one-hot features (call duration dropped as leakage),
#    stratified 70/30 split, AUC, threshold table 0.2 to 0.7 and coefficient importance.
# 2) statsmodels Logit on 10 interpretable predictors for the equation, p-values and pseudo R2.
# 3) ROC curve with the 0.3 / 0.4 / 0.5 cutoffs marked.
# Input: data/bank-additional_csv.xlsx (target y = yes/no)

# =====================================================================
# Part 1: class-weighted model, metrics, threshold table and feature importance
# =====================================================================
import pandas as pd, numpy as np, json
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, roc_auc_score
import statsmodels.api as sm

np.random.seed(42)
df = pd.read_excel('data/bank-additional_csv.xlsx').drop(columns=['duration'])
df['y_bin'] = (df['y']=='yes').astype(int)
df = df.drop(columns=['y'])
X = df.drop(columns=['y_bin']); y = df['y_bin']
num_cols = ['age','campaign','pdays','previous','emp.var.rate','cons.price.idx','cons.conf.idx','euribor3m','nr.employed']
cat_cols = [c for c in X.columns if c not in num_cols]
X_enc = pd.get_dummies(X, columns=cat_cols, drop_first=True)
Xtr, Xte, ytr, yte = train_test_split(X_enc, y, test_size=0.30, stratify=y, random_state=42)
scaler = StandardScaler()
Xtr_s = Xtr.copy(); Xte_s = Xte.copy()
Xtr_s[num_cols] = scaler.fit_transform(Xtr[num_cols]); Xte_s[num_cols] = scaler.transform(Xte[num_cols])
clf = LogisticRegression(class_weight='balanced', max_iter=5000, solver='liblinear')
clf.fit(Xtr_s, ytr); proba = clf.predict_proba(Xte_s)[:,1]

def cm(t):
    p=(proba>=t).astype(int); tn,fp,fn,tp=confusion_matrix(yte,p).ravel(); return int(tn),int(fp),int(fn),int(tp)
rows=[]
for t in [0.2,0.3,0.4,0.5,0.6,0.7]:
    tn,fp,fn,tp=cm(t); se=tp/(tp+fn); sp=tn/(tn+fp); pr=tp/(tp+fp) if tp+fp else 0
    rows.append({'t':t,'sens':round(se,3),'spec':round(sp,3),'prec':round(pr,3),'calls':tp+fp,'tp':tp,'fp':fp,'hit':round(tp/(tp+fp),3) if tp+fp else 0})
tn,fp,fn,tp=cm(0.5)
auc=float(roc_auc_score(yte,proba))

# feature importance ranking (balanced clf coefficients)
coefs = pd.Series(clf.coef_[0], index=X_enc.columns).sort_values()
top_pos = coefs.tail(6)[::-1]
top_neg = coefs.head(6)
imp = {'pos':[(k,round(v,3)) for k,v in top_pos.items()], 'neg':[(k,round(v,3)) for k,v in top_neg.items()]}

out={'rows':rows,'auc':round(auc,3),'base_rate':round(float(y.mean()),4),
     'balanced':{'tn':tn,'fp':fp,'fn':fn,'tp':tp,'sens':round(tp/(tp+fn),3),'spec':round(tn/(tn+fp),3),'prec':round(tp/(tp+fp),3),'acc':round((tp+tn)/(tp+tn+fp+fn),3),'calls':tp+fp,'hit':round(tp/(tp+fp),3)},
     'n_train':len(ytr),'n_test':len(yte),'n_features':X_enc.shape[1],'importance':imp}
json.dump(out, open('threshold_results.json','w'), indent=2)
print("Saved threshold + importance results")
print(json.dumps(imp, indent=2))

# =====================================================================
# (equation, p-values, pseudo R2), saved to sm_results.json
# =====================================================================
import pandas as pd, numpy as np, json
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import statsmodels.api as sm

np.random.seed(42)
df = pd.read_excel('data/bank-additional_csv.xlsx').drop(columns=['duration'])
df['y_bin'] = (df['y']=='yes').astype(int)

# Build the interpretable 10-predictor model (matching the report's equation)
df['contact_telephone'] = (df['contact']=='telephone').astype(int)
df['poutcome_success'] = (df['poutcome']=='success').astype(int)
df['poutcome_nonexistent'] = (df['poutcome']=='nonexistent').astype(int)
df['month_mar'] = (df['month']=='mar').astype(int)

feat = ['age','campaign','previous','emp.var.rate','cons.price.idx','euribor3m',
        'contact_telephone','poutcome_success','poutcome_nonexistent','month_mar']
X = df[feat].copy(); y = df['y_bin']
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.30, stratify=y, random_state=42)

# standardise numerics
num = ['age','campaign','previous','emp.var.rate','cons.price.idx','euribor3m']
sc = StandardScaler()
Xtr_s = Xtr.copy(); Xtr_s[num] = sc.fit_transform(Xtr[num])
Xtr_sm = sm.add_constant(Xtr_s)
model = sm.Logit(ytr.values, Xtr_sm.astype(float)).fit(disp=0)
print("n_train =", len(ytr))
print("Pseudo R2:", round(model.prsquared,3))
print("LLR p-value:", model.llr_pvalue)
print()
res = pd.DataFrame({'coef':model.params.round(3),'p':model.pvalues.round(4)})
print(res)
json.dump({'coef':model.params.round(3).to_dict(),'p':model.pvalues.round(4).to_dict(),
           'prsq':round(model.prsquared,3),'n_train':len(ytr)}, open('sm_results.json','w'), indent=2)

# =====================================================================
# =====================================================================
import pandas as pd, numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_curve, roc_auc_score
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

np.random.seed(42)
df = pd.read_excel('data/bank-additional_csv.xlsx').drop(columns=['duration'])
df['y_bin'] = (df['y']=='yes').astype(int); df=df.drop(columns=['y'])
X=df.drop(columns=['y_bin']); y=df['y_bin']
num_cols=['age','campaign','pdays','previous','emp.var.rate','cons.price.idx','cons.conf.idx','euribor3m','nr.employed']
cat_cols=[c for c in X.columns if c not in num_cols]
X_enc=pd.get_dummies(X,columns=cat_cols,drop_first=True)
Xtr,Xte,ytr,yte=train_test_split(X_enc,y,test_size=0.30,stratify=y,random_state=42)
sc=StandardScaler(); Xtr_s=Xtr.copy(); Xte_s=Xte.copy()
Xtr_s[num_cols]=sc.fit_transform(Xtr[num_cols]); Xte_s[num_cols]=sc.transform(Xte[num_cols])
clf=LogisticRegression(class_weight='balanced',max_iter=5000,solver='liblinear'); clf.fit(Xtr_s,ytr)
proba=clf.predict_proba(Xte_s)[:,1]
fpr,tpr,thr=roc_curve(yte,proba); auc=roc_auc_score(yte,proba)

fig,ax=plt.subplots(figsize=(6.2,5.2))
ax.plot(fpr,tpr,color='#2E74B5',lw=2.2,label=f'Model (AUC = {auc:.3f})')
ax.plot([0,1],[0,1],'--',color='#999999',lw=1.3,label='Random (AUC = 0.500)')

# Mark the threshold operating points
pts={0.5:('0.5',None),0.4:('0.4',None),0.3:('0.3',None)}
from sklearn.metrics import confusion_matrix
for t in [0.3,0.4,0.5]:
    p=(proba>=t).astype(int); tn,fp,fn,tp=confusion_matrix(yte,p).ravel()
    x=fp/(fp+tn); yv=tp/(tp+fn)
    ax.plot(x,yv,'o',color='#C00000',ms=7,zorder=5)
    ax.annotate(f'  cutoff {t}',(x,yv),fontsize=9,color='#C00000',va='center')

ax.set_xlabel('False Positive Rate (1 - Specificity)',fontsize=11)
ax.set_ylabel('True Positive Rate (Sensitivity)',fontsize=11)
ax.set_title('ROC Curve - Balanced Logistic Regression',fontsize=12,fontweight='bold',color='#2E74B5')
ax.legend(loc='lower right',fontsize=10)
ax.grid(alpha=0.3); ax.set_xlim(-0.02,1.02); ax.set_ylim(-0.02,1.02)
plt.tight_layout()
plt.savefig('roc_curve.png',dpi=150,bbox_inches='tight')
print("ROC saved, AUC =",round(auc,3))

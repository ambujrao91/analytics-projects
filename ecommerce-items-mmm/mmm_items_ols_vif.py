# E-commerce items per order: Codes the Yes/No and device columns, fits OLS on all predictors and prints the VIF of each.
# Data: MMM.xlsx, sheet MMM, in a data/ folder.

import pandas as pd, numpy as np, random, statsmodels.api as sm
np.random.seed(42); random.seed(42)
df=pd.read_excel('data/MMM.xlsx','MMM')
for c in df.columns:
    if str(df[c].dtype) in ('object','str'):
        v=df[c].str.strip().str.upper()
        df[c]=(v=='PHONE').astype(int) if c=='Browsing media' else (v=='YES').astype(int)
y=df['Number of items']; X=sm.add_constant(df.drop(columns='Number of items'))
m=sm.OLS(y,X).fit(); print(m.summary())
from statsmodels.stats.outliers_influence import variance_inflation_factor as vif
print({c:round(vif(X.values,i),2) for i,c in enumerate(X.columns) if c!='const'})

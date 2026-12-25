# Used car resale price: Refit after dropping the four insignificant dummies (population regression equation).
# Data: Car_Data_Clean.xlsx (2,095 listings, dummy-encoded) in a data/ folder.

import pandas as pd
import statsmodels.api as sm

df = pd.read_excel('data/Car_Data_Clean.xlsx')
y = df['selling_price']
drop_cols = ['selling_price','name_Volkswagen','seller_type_Trustmark Dealer','fuel_LPG','owner_Fourth & Above Owner']
X = df.drop(columns=drop_cols)
X = sm.add_constant(X)
model2 = sm.OLS(y, X).fit()
print(model2.summary())
print()
print('R2 full model (sample):', 0.786)
print('R2 population model:', model2.rsquared, model2.rsquared_adj)

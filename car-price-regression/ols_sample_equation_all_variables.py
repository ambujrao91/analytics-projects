# Used car resale price: OLS of selling price on every variable, including all brand, fuel, seller, transmission and owner dummies (sample regression equation).
# Data: Car_Data_Clean.xlsx (2,095 listings, dummy-encoded) in a data/ folder.

import pandas as pd
import statsmodels.api as sm

df = pd.read_excel('data/Car_Data_Clean.xlsx')
y = df['selling_price']
X = df.drop(columns=['selling_price'])
X = sm.add_constant(X)
model = sm.OLS(y, X).fit()
print(model.summary())

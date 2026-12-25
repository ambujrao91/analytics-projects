# Edible oil sales drivers: OLS of value sales on volume, average price and month as a categorical variable, with January as the base.
# Data: oil_sales_assignment_dataset.csv in a data/ folder.

import pandas as pd
import statsmodels.formula.api as smf

df = pd.read_csv('data/oil_sales_assignment_dataset.csv')
df['month'] = df['month'].astype('category')

model = smf.ols('value_sales ~ volume_sales + average_price + C(month)', data=df).fit()
print(model.summary())
print("\nR-squared:", model.rsquared)
print("Adjusted R-squared:", model.rsquared_adj)

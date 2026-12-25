# Used car resale price: Range of each continuous variable and the missing-value count, for the variable description.
# Data: Car_Data_Clean.xlsx (2,095 listings, dummy-encoded) in a data/ folder.

import pandas as pd
df = pd.read_excel('data/Car_Data_Clean.xlsx')
cont_cols = ['year','selling_price','km_driven','seats','max_power (in bph)','Mileage','Engine (CC)']
for c in cont_cols:
    print(c, df[c].min(), df[c].max())
print()
# check for NA
print(df.isna().sum().sum())

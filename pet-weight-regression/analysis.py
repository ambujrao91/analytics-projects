# Pawfule: estimate a dog breed's average weight (lbs) from six trait ratings.
# OLS on the full sample, LinearRegression on an 80/20 split (random_state = 42), MAE against a
# predict-the-mean baseline, and standardised coefficients as predictor importance.
# Input: breeds.csv (DogTime breed traits, github.com/VildMedPap/dogbreeds)

import pandas as pd
import numpy as np
import re
import statsmodels.api as sm
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error
from sklearn.preprocessing import StandardScaler

pd.set_option('display.width', 160)

df = pd.read_csv('breeds.csv')

# ---- Parse weight range strings into a numeric midpoint (lbs) ----
def parse_weight(w):
    if pd.isna(w):
        return np.nan
    nums = re.findall(r'\d+\.?\d*', str(w))
    nums = [float(n) for n in nums]
    if len(nums) == 0:
        return np.nan
    if len(nums) == 1:
        return nums[0]
    return sum(nums) / len(nums)

df['avg_weight_lbs'] = df['weight'].apply(parse_weight)

# ---- Select variables (same 6 behavioural/physical traits used in the Pawfule clustering project) ----
iv_cols = {
    'e1_energy_level': 'Energy_Level',
    'e3_exercise_needs': 'Exercise_Needs',
    'c1_amount_of_shedding': 'Shedding',
    'a1_adapts_well_to_apartment_living': 'Apartment_Adaptability',
    'd1_easy_to_train': 'Trainability',
    'e4_potential_for_playfulness': 'Playfulness'
}

work = df[['breed'] + list(iv_cols.keys()) + ['avg_weight_lbs', 'breed_group']].rename(columns=iv_cols)
work = work.dropna()
print("Rows after cleaning:", len(work))
print(work.head())
print(work.describe())

work.to_csv('pawfule_regression_dataset.csv', index=False)

X_cols = list(iv_cols.values())
y_col = 'avg_weight_lbs'

X = work[X_cols]
y = work[y_col]

# =========================================================
# STEP 3: LINEAR REGRESSION (statsmodels) - full sample, R-squared, coefficients
# =========================================================
X_sm = sm.add_constant(X)
ols_model = sm.OLS(y, X_sm).fit()
print("\n\n===== OLS REGRESSION SUMMARY (Full Sample) =====")
print(ols_model.summary())

with open('ols_summary.txt', 'w') as f:
    f.write(str(ols_model.summary()))

# =========================================================
# STEP 4: ML MODEL - Linear Regression w/ train-test split
# =========================================================
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

lr = LinearRegression()
lr.fit(X_train, y_train)
y_pred = lr.predict(X_test)

print("\n\n===== ML LINEAR REGRESSION (80/20 split, random_state=42) =====")
print("Intercept:", lr.intercept_)
print("Coefficients:")
for c, coef in zip(X_cols, lr.coef_):
    print(f"  {c}: {coef:.4f}")

r2_test = lr.score(X_test, y_test)
print("R^2 on test set:", r2_test)

# =========================================================
# STEP 5: MAE for ML model vs MAE Base (baseline = predict mean of y_train)
# =========================================================
mae_model = mean_absolute_error(y_test, y_pred)
baseline_pred = np.full_like(y_test, fill_value=y_train.mean(), dtype=float)
mae_base = mean_absolute_error(y_test, baseline_pred)

print("\n\n===== MAE COMPARISON =====")
print(f"MAE (ML Linear Regression model): {mae_model:.3f} lbs")
print(f"MAE (Baseline - predict mean weight): {mae_base:.3f} lbs")
print(f"Improvement over baseline: {(1 - mae_model/mae_base)*100:.1f}%")

# =========================================================
# STEP 6: PREDICTOR IMPORTANCE (standardized coefficients)
# =========================================================
scaler_X = StandardScaler()
scaler_y = StandardScaler()
X_scaled = scaler_X.fit_transform(X)
y_scaled = scaler_y.fit_transform(y.values.reshape(-1, 1)).ravel()

lr_std = LinearRegression()
lr_std.fit(X_scaled, y_scaled)

print("\n\n===== STANDARDIZED COEFFICIENTS (Predictor Importance) =====")
importance = sorted(zip(X_cols, lr_std.coef_), key=lambda x: -abs(x[1]))
for name, coef in importance:
    print(f"  {name}: {coef:.4f}")

# Save key numbers to a small json for the report writer
import json
results = {
    'n': int(len(work)),
    'ols_r2': float(ols_model.rsquared),
    'ols_adj_r2': float(ols_model.rsquared_adj),
    'ols_params': {k: float(v) for k, v in ols_model.params.items()},
    'ols_pvalues': {k: float(v) for k, v in ols_model.pvalues.items()},
    'ols_fvalue': float(ols_model.fvalue),
    'ols_f_pvalue': float(ols_model.f_pvalue),
    'ml_intercept': float(lr.intercept_),
    'ml_coefs': {c: float(coef) for c, coef in zip(X_cols, lr.coef_)},
    'ml_r2_test': float(r2_test),
    'mae_model': float(mae_model),
    'mae_base': float(mae_base),
    'mae_improvement_pct': float((1 - mae_model/mae_base)*100),
    'std_importance': [(n, float(c)) for n, c in importance],
    'y_mean': float(y.mean()),
    'y_std': float(y.std()),
    'y_train_mean': float(y_train.mean()),
    'n_train': int(len(X_train)),
    'n_test': int(len(X_test))
}
with open('results.json', 'w') as f:
    json.dump(results, f, indent=2)

print("\n\nDone. Results saved to results.json")

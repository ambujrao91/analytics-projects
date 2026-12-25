# Pawfule: actual vs predicted weight on the test set, and standardised predictor importance.
# Input: files written by analysis.py (run that first). Output: regression_charts.png

import pandas as pd, numpy as np, json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split

work = pd.read_csv('pawfule_regression_dataset.csv')
X_cols = ['Energy_Level','Exercise_Needs','Shedding','Apartment_Adaptability','Trainability','Playfulness']
X = work[X_cols]; y = work['avg_weight_lbs']
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
lr = LinearRegression().fit(X_train, y_train)
y_pred = lr.predict(X_test)

plt.rcParams['font.family'] = 'DejaVu Sans'
fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))

# Actual vs predicted
axes[0].scatter(y_test, y_pred, alpha=0.6, color='#1F4E79', edgecolor='white', s=55)
lims = [0, max(y_test.max(), y_pred.max())+10]
axes[0].plot(lims, lims, '--', color='#C00000', linewidth=1.5, label='Perfect prediction')
axes[0].set_xlabel('Actual Avg Weight (lbs)')
axes[0].set_ylabel('Predicted Avg Weight (lbs)')
axes[0].set_title('Actual vs Predicted Weight (Test Set)', fontsize=11, fontweight='bold', color='#1F4E79')
axes[0].legend(frameon=False, fontsize=8)
axes[0].grid(alpha=0.25)

# Predictor importance bar chart
with open('results.json') as f:
    res = json.load(f)
names, coefs = zip(*res['std_importance'])
colors = ['#1F4E79' if c < 0 else '#2E75B6' for c in coefs]
order = np.argsort([abs(c) for c in coefs])
names_o = [names[i] for i in order]
coefs_o = [coefs[i] for i in order]
colors_o = [colors[i] for i in order]
axes[1].barh(names_o, coefs_o, color=colors_o)
axes[1].axvline(0, color='black', linewidth=0.8)
axes[1].set_title('Standardized Predictor Importance', fontsize=11, fontweight='bold', color='#1F4E79')
axes[1].set_xlabel('Standardized Coefficient (Beta)')
axes[1].grid(alpha=0.25, axis='x')

plt.tight_layout()
plt.savefig('regression_charts.png', dpi=200, bbox_inches='tight')
print("saved")

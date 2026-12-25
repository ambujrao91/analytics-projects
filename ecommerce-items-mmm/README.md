# E-commerce items per order

**Question.** Which marketing, browsing and basket variables drive the number of items a customer buys?

**Result.** R² 0.843 (adjusted 0.822) on 150 customers, with every VIF below 3.5. Apparel, footwear, basket value and exchanges raise item count; home products lower it.

Linear regression with VIF checks · Python, statsmodels

## Files
- `mmm_items_ols_vif.py`: Codes the Yes/No and device columns, fits OLS on all predictors and prints the VIF of each.

## Data
MMM.xlsx, sheet MMM, in a data/ folder. The data is not included in this repository.

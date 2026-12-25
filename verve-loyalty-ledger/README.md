# Verve Wellness: The Loyalty Ledger

**Question.** For a D2C wellness brand: which customer segments exist, which promotions create value for each, and how should a Rs 80 lakh festive budget be split?

**Result.** Top 5 finalist at IIM Bangalore's Data Beyond Boundaries; about Rs 56 of customer lifetime value gained per Rs 1 of offer spend

Segmentation · Aug 2026 · Team of three, case competition · Excel (K-means, Solver, Analysis ToolPak), Python for workbook build

## What I did
- Cleaned transactions, events and campaign data, and built RFM, discount dependence, engagement and churn-risk features.
- Segmented 452 customers with K-means (k = 5) on monetary value, discount dependence, app engagement and churn risk, plus a rule-based onboarding segment for 98 customers with no orders.
- Checked the segments against the prior year's segments with chi-square.
- Modelled offer redemption with logistic regression fitted by maximum likelihood in Excel Solver, and CLV uplift and margin with linear regression.
- Allocated the budget with a value-ranked rule: fund the best offer per segment only if its net value stays positive under a conservative case.

## What I found
- Flat discounts win redemptions but lose margin and lifetime value.
- Recognition offers (loyalty points, early access) win on value and margin in all six segments.
- Budget split: 19% offers, 10% reserve, 71% acquisition.
- Margin model R-squared 0.65; CLV uplift model R-squared 0.11, so uplift figures are read as directional.

## Judgement calls
- A final quality check found that uplift was averaged over all targeted customers and then multiplied by redemption again, which double-counted non-response. Fixing it changed the offer for two segments.
- We reported value per rupee spent instead of a crore-level total, because the total depends on scaling a 550-customer file to the full base.

## Next step
Run a controlled pilot on two segments to turn the associational uplift into a causal estimate.

## Files
- `01_build_scaffold_workbook.py`

The datasets are not included in this repository. Each script names the input file it expects; place it at that path before running.

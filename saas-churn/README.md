# B2B SaaS churn early-warning model

**Question.** Which paying customers of a B2B invoicing SaaS will churn in the next 90 days, early enough for a small customer success team to act?

**Result.** Calling the top 15% of the risk ranking reaches two thirds of churners; logistic regression AUC 0.916

Prediction · Oct 2026 · Course project · Python, scikit-learn, statsmodels

## What I did
- Cleaned 2,000 customers (32 fields) to 1,972: inconsistent spellings, text-stored revenue, mixed Yes/No codes, four date formats and impossible values.
- Treated two kinds of blank on their meaning: no tickets became zero resolution time, and a skipped NPS survey became its own flag.
- Kept the snapshot date strict so nothing after it, and never the target, was used to build a predictor; filled remaining blanks with training-row medians after the split.
- Compared logistic regression, a decision tree, random forest and Naive Bayes on test AUC with a stratified 80/20 split, then added eight engineered features with every model's settings unchanged.

## What I found
- Logistic regression with the new features had the best test AUC (0.916), ahead of Naive Bayes (0.880) and random forest (0.872).
- Top 15% of the ranking: 73% churn rate, 4.4 times the average, two thirds of all churners.
- Silence is a warning sign: customers who skipped the NPS survey churn at 28% against 10%, and those with no tickets at 23% against 10% for one to three tickets.
- Monthly billing churns at 25% against 3% for annual; usage trend matters more than usage level.

## Judgement calls
- Chose on AUC, not accuracy, since predicting no churn for everyone is already 83.5% accurate.
- Rejected the fully grown decision tree: 100% on training data, below baseline accuracy on test.
- Kept a 16-term readable equation (test AUC 0.888) to explain drivers, and the full model to score customers.
- Stated that the model shows who is at risk, not what will make them stay.

## Next step
Re-check on the next quarter's customers and size the call list by the team's capacity and the cost of each intervention.

## Files
- `customer_churn_prediction.py`

The datasets are not included in this repository. Each script names the input file it expects; place it at that path before running.

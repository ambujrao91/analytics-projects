# Three classification problems with logistic regression

**Question.** Which bank customers will take a term deposit, which FMCG orders will lose money, and which drivers will accept an in-car coupon?

**Result.** Picked cutoffs by business cost, not by accuracy: the default bank model was 90% accurate but caught only 18.5% of subscribers

Prediction · Jul 2026 · Individual project · Python (statsmodels, scikit-learn), Excel Solver

## What I did
- Bank (UCI Bank Marketing, 4,119 customers): dropped call duration as leakage, trained a class-weighted model on a stratified 70/30 split, and built a threshold table.
- FMCG (3,200 orders, synthetic data in the Kaggle Indian Store Data layout): fitted an interpretable Logit for odds ratios, then a classifier on a 75/25 split; chose a 0.275 cutoff from a threshold table.
- Coupon (UCI In-Vehicle Coupon, 2,934 rows): built the logistic model in Excel, fitted by maximum likelihood with Solver, and evaluated it with a confusion matrix and false negative rate.

## What I found
- Bank: the unweighted model reached 89.9% accuracy with 18.5% sensitivity, which is useless for a sales team; class weighting and a lower cutoff fixed that.
- Coupon: 77% recall on coupon acceptance.
- FMCG: discount depth showed up as the clearest driver of loss-making orders.

## Judgement calls
- Leakage check first: call duration is only known after the call, so it cannot be used to decide whom to call.
- Each cutoff was set by which error costs more for that business, and stated in the report.

## Next step
Add a lift chart so a campaign manager can see how many calls are needed per extra subscriber.

## Files
- `bank_term_deposit_logistic_regression.py`
- `fmcg_loss_making_orders_logistic_regression.py`
- `coupon_logistic_regression_excel_solver.py`

The datasets are not included in this repository. Each script names the input file it expects; place it at that path before running.

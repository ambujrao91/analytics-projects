# Borrower revenue prediction

**Question.** For a digital personal lender, how much net revenue will a new borrower bring in their first 12 months, so credit and collections can focus where it matters?

**Result.** Gradient boosting cut prediction error 54%: MAE Rs 7,341 against Rs 15,986 for a no-model baseline

Prediction · Oct 2026 · Course project · Python, scikit-learn

## What I did
- Cleaned 2,000 borrower records (25 fields) down to 1,970: duplicates, text-stored income, inconsistent category spellings, impossible ages and bureau scores, sign and unit errors.
- Stated the expected direction of every variable before modelling, then checked each against an OLS regression on training rows only.
- Compared linear regression, a regression tree, random forest and gradient boosting on one 70/30 split, judged on MAE against a predict-the-average baseline, with 5-fold cross-validation as a check.
- Engineered loan_at_risk (loan amount if the borrower is more than 30 days late in the first 90 days), which lowered error for both linear and tree models.

## What I found
- Selected model: gradient boosting with loan_at_risk, test MAE Rs 7,341 (54% below baseline), R-squared 0.70; cross-validation MAE Rs 7,318 agrees.
- Early lateness and loan size carry about 77% of the model's importance. The 66 borrowers more than 30 days late lost about Rs 70,700 each; everyone else earned about Rs 17,600.
- Gig workers average Rs 2,478 against over Rs 16,000 for salaried and self-employed borrowers.
- Channel differences mostly disappear once borrower quality is in the model.

## Judgement calls
- Chose on MAE, as the brief asked, even though random forest had a marginally higher R-squared.
- Did not trust the single regression tree: its test MAE looked fine but its MSE and cross-validation error were the worst, a sign of a few very large misses.
- Kept a readable linear equation alongside the selected model, since tree importance shows how much a variable matters but not in which direction.

## Next step
Add cost of funds, servicing and acquisition cost per channel so the channel recommendation can be acted on, and re-check the model on newer borrowers.

## Files
- `borrower_value_prediction.py`

The datasets are not included in this repository. Each script names the input file it expects; place it at that path before running.

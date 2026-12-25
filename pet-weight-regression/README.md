# Estimating a dog's weight from a trait survey

**Question.** For a pet-tech app, can six quick onboarding questions estimate a dog's weight when the owner doesn't know it?

**Result.** Cut average error to 21.6 lbs from 30.2 lbs for a no-model guess

Prediction · Jul 2026 · Individual · Python (statsmodels, scikit-learn)

## What I did
- Used public trait ratings for 343 breeds: energy, exercise needs, shedding, apartment fit, trainability, playfulness.
- Fitted OLS on the full sample and a scikit-learn model on an 80/20 split, with standardised coefficients.

## What I found
- R-squared 0.45 on the full sample, 0.38 on the test set.
- Mean absolute error 21.6 lbs against 30.2 lbs for the baseline, 28% lower.

## Judgement calls
- Good enough to pre-fill a weight band in onboarding, not to set a feeding amount.

## Next step
Add a size question, which would likely do more than any trait rating.

## Files
- `analysis.py`
- `chart.py`

The datasets are not included in this repository. Each script names the input file it expects; place it at that path before running.

# Used car resale price

**Question.** What drives the resale price of a used car, and which variables can be dropped without losing explanatory power?

**Result.** Full model R² 0.786 on 2,095 listings; the final equation keeps only significant variables at R² 0.785.

Linear regression (OLS) · Python, statsmodels

## Files
- `variable_ranges.py`: Range of each continuous variable and the missing-value count, for the variable description.
- `ols_sample_equation_all_variables.py`: OLS of selling price on every variable, including all brand, fuel, seller, transmission and owner dummies (sample regression equation).
- `ols_population_equation_significant_only.py`: Refit after dropping the four insignificant dummies (population regression equation).

## Data
Car_Data_Clean.xlsx (2,095 listings, dummy-encoded) in a data/ folder. The data is not included in this repository.

# Monthly demand forecasting

**Question.** Which forecasting method best predicts a monthly demand series with trend and seasonality, and what does the next year look like?

**Result.** On 129 months of demand, autoregression on the same month last year had the lowest error (MAPE 4.2%), just ahead of Holt-Winters (4.4%). Seasonal regression (17.1%) and seasonal naive (18.3%) trailed.

Time series forecasting · Excel

## Models and Excel formulas
Monthly demand sits in column B, rows 2 to 130 (Jan-86 to Sep-96).

**Seasonal autoregression, Sales(t) = a + b x Sales(t-12).** Pairs each month with the same month a year earlier (C3 `=B14`, D3 `=B2`, filled to row 119). Intercept `=INTERCEPT(C3:C119,D3:D119)`, slope `=SLOPE(C3:C119,D3:D119)`. Prediction `=$K$2+($K$3*B2)` from row 14, extended to row 142 for the Oct-96 to Sep-97 forecast. Result: a = 6.09, b = 1.139, RMSE 3.40, MAPE 4.2%.

**Seasonal regression.** Time trend plus month dummies M1 to M11 (December as base), fitted with Data Analysis > Regression or `=TREND($B$2:$B$130,$C$2:$N$130,C2:N2)`. Linear trend: RMSE 9.99, MAPE 17.1%. Adding a squared time term brings MAPE to 3.8%.

**Holt-Winters (Winter's method).** Level, trend and seasonal smoothing with alpha 0.34, beta 0.08 and gamma 0.67, chosen with Solver (GRG Nonlinear) to minimise RMSE. MAPE 4.4%.

**Seasonal naive.** Same month last year plus the average month-on-month change since then. MAPE 18.3%.

## Error measures
For each month: squared error `=(B14-E14)^2`, percentage error `=(B14-E14)/B14`, absolute percentage error `=ABS(G14)`. Summary: RMSE `=SQRT(AVERAGE(F14:F130))`, MPE `=AVERAGE(G14:G130)`, MAPE `=AVERAGE(H14:H130)`.

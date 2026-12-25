# Electric motorcycles in Delhi NCR

**Question.** What holds Delhi NCR two-wheeler buyers back from electric motorcycles, and what would move them?

**Result.** Battery durability, not range, is the trust gap holding back EV motorcycle buyers

Survey and statistics · Sep 2026 · Group project · Python (SciPy), Excel

## What I did
- Surveyed 25 Delhi NCR two-wheeler owners and buyers about three electric models.
- Recoded responses and ran chi-square, one- and two-sample t-tests, correlation, ANOVA and regression, cross-checked in Python.
- Built an Excel workbook with live formulas for each test.

## What I found
- Subsidy awareness and price sensitivity are linked (chi-square 14.58 against a 3.84 critical value).
- Confidence in performance is above neutral (t 2.83, p 0.009); confidence in durability is below it (t -2.09, p 0.048); range adequacy is not significant (p 0.23).
- Willingness to pay differs by occupation (ANOVA F 3.47, p 0.034).
- Durability confidence alone explains 60% of the variation in willingness to pay (R-squared 0.60), and price-sensitive buyers trust durability far less (1.80 vs 3.13, p 0.0001).

## Judgement calls
- With 25 responses the results are directional; the report says so.

## Next step
Repeat with a larger sample split by commuter and enthusiast buyers.

## Files
- `01_python_tests_scipy.py`
- `02_kmeans_k2_survey_segments.py`
- `03_recode_data_to_json.py`
- `workbook_build/build_stats_xlsx_1.py`
- `workbook_build/build_stats_xlsx_2.py`
- `workbook_build/build_stats_xlsx_3.py`
- `workbook_build/build_stats_xlsx_4.py`
- `workbook_build/build_stats_xlsx_5.py`
- `workbook_build/build_stats_xlsx_6.py`
- `workbook_build/build_stats_xlsx_7.py`
- `workbook_build/build_stats_xlsx_8_post_build_fixes.py`

The datasets are not included in this repository. Each script names the input file it expects; place it at that path before running.

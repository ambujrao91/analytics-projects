# Happiness survey

**Question.** Which constructs from a Bhagavad Gita based survey instrument explain happiness, meaning and emotional control, and do the outcomes differ by generation and gender?

**Result.** 97 respondents. Decision trees with Mann-Whitney tests at each split, permutation and bootstrap checks, one-way ANOVA with Tukey HSD by generation, and Welch t-tests with Cohen's d by gender.

Decision trees, ANOVA, t-tests · Python, scikit-learn, SciPy

## Files
- `analysis.py`: Core module: one decision tree per outcome on the eight construct medians, split tests, leaf rules, permutation null R² and bootstrap stability.
- `extra.py`: Loads the ANOVA and gender data and defines Cohen's d, Hedges' g and related helpers.
- `build_json.py`: Computes every reported number (trees, ANOVA, Tukey HSD, Welch t-test, effect sizes) into docdata.json.
- `excel_fmt.py`: Recomputes the ANOVA and t-test tables in the layout of Excel's Analysis ToolPak.
- `trees_orig.py`: Draws the three decision tree diagrams.
- `med_xlsx.py`: Builds a workbook of median values by gender and generation with live formulas.

## Data
The survey workbooks (Data-Cleaned.xlsx and the ANOVA and gender sheets) in a data/ folder. The data is not included in this repository.

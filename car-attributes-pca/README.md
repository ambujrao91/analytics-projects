# Car purchase attributes

**Question.** Which of 15 car purchase attributes measure the same underlying thing, and how many dimensions do buyers really weigh?

**Result.** Two components explain 65% of the variance: practicality and cost of ownership, and performance and brand appeal. Safety and size are explained least.

Principal component analysis · Python, NumPy

## Files
- `pca.py`: PCA on the 15 x 15 correlation matrix: eigenvalues, Kaiser rule, loadings, Varimax rotation and communalities.
- `component_matrix_table.py`: Prints the unrotated component matrix with squared loadings and communalities.

## Data
None. The correlation matrix is typed into pca.py. The data is not included in this repository.

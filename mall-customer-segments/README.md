# Mall customer segments

**Question.** How do mall customers group by age, income and spending, and how many segments are worth acting on?

**Result.** Six segments chosen on the elbow and silhouette checks (silhouette about 0.43), with robustness tested at k = 4, 5 and 7.

K-means clustering · Python, scikit-learn

## Files
- `kmeans_segmentation_final.py`: Z-scales the three variables, runs the elbow and silhouette checks, fits k = 6, profiles the clusters and tests other values of k.

## Data
Mall_Customers.csv (200 rows) in a data/ folder. The data is not included in this repository.

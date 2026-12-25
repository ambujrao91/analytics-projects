# Quick commerce and dog breed segmentation

**Question.** Do 947,752 quick-commerce orders fall into natural segments that differ by company, city or category? And can dog breeds be grouped for a pet-food brand?

**Result.** City and platform, not basket or payment method, decide which kind of order a quick-commerce delivery becomes

Segmentation · Jun to Jul 2026 · Course project · Python (scikit-learn), Excel K-means

## What I did
- Z-scaled seven order fields and ran K-means for k = 2, 3 and 4 on all 947,752 orders (8 companies, 12 cities).
- Rebuilt K-means in Excel on an 800-row sample using circular references, so every centroid update is visible.
- Tested cluster membership against company, city, category and payment method with chi-square and Cramer's V.
- Applied the same method to 391 dog breeds on seven attributes.

## What I found
- Orders: three readable groups from an 800-order sample: far and slow (older customers), mid-distance small baskets (younger customers, weakest delivery partner rating), and close, fast, highest-spend orders (38% of orders).
- City (Cramer's V 0.23) and platform (0.18) are significantly linked to the groups; product category and payment method are not. 69% of Delhi orders land in the close, fast group; 65% of Haridwar orders in the far, slow one.
- Separation is modest (silhouette about 0.11), which the report states plainly.
- Dog breeds: k = 3 explains 42% of variance and splits breeds into calm and adaptable, large and active, and compact but playful; clusters align with size (Cramer's V 0.41) and breed group (0.36).

## Judgement calls
- Chose k = 3 over k = 2 despite a lower silhouette, because the third group explained 7 more points of variance and was the one that made the result actionable.
- Kept a weak silhouette in the write-up rather than hiding it.
- For dog breeds, the useful finding was that size alone is a poor filter for apartment fit.

## Next step
Segment customers rather than orders, using repeat behaviour.

## Files
- `quick_commerce/01_full_data_kmeans_k2_k3_k4.py`
- `quick_commerce/02_sample_800_seed24_and_init_centroids.py`
- `quick_commerce/03_build_part1_raw_notes_clean_scaled.py`
- `quick_commerce/04_build_part2_k2_k3_k4_circular_sheets.py`
- `quick_commerce/05_metrics_centroids_chisquare_from_excel.py`
- `quick_commerce/06_build_part3_attributes_chisquare_order_sheets.py`
- `dog_breeds/01_kmeans_manual_k2_k3_k4.py`
- `dog_breeds/02_convergence_log.py`
- `dog_breeds/03_build_circular_workbook_k2_k3_k4.py`
- `dog_breeds/04_cluster_attribute_analysis_and_iferror_fix.py`
- `dog_breeds/05_report_stats_from_K_means_final.py`

The datasets are not included in this repository. Each script names the input file it expects; place it at that path before running.

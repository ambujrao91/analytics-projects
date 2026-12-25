# Analytics projects

Machine learning, statistics and analytics projects by Ambuj Singh Rao, MBA Analytics at SOIL Institute of Management. Each folder has a README with the business question, the result, the method and the judgement calls behind it.

Portfolio with written reports and CV: [analytics-portfolio-drab.vercel.app](https://analytics-portfolio-drab.vercel.app) · [LinkedIn](https://www.linkedin.com/in/ambujrao/)

## Main projects

| Project | Kind | Result |
|---|---|---|
| [Borrower revenue prediction](borrower-revenue/) | Prediction | Gradient boosting cut prediction error 54%: MAE Rs 7,341 against Rs 15,986 for a no-model baseline |
| [B2B SaaS churn early-warning model](saas-churn/) | Prediction | Calling the top 15% of the risk ranking reaches two thirds of churners; logistic regression AUC 0.916 |
| [Three classification problems with logistic regression](bank-fmcg-coupon-logit/) | Prediction | Picked cutoffs by business cost, not by accuracy: the default bank model was 90% accurate but caught only 18.5% of subscribers |
| [Estimating a dog's weight from a trait survey](pet-weight-regression/) | Prediction | Cut average error to 21.6 lbs from 30.2 lbs for a no-model guess |
| [Verve Wellness: The Loyalty Ledger](verve-loyalty-ledger/) | Segmentation | Top 5 finalist at IIM Bangalore's Data Beyond Boundaries; about Rs 56 of customer lifetime value gained per Rs 1 of offer spend |
| [Quick commerce and dog breed segmentation](quick-commerce-kmeans/) | Segmentation | City and platform, not basket or payment method, decide which kind of order a quick-commerce delivery becomes |
| [Electric motorcycles in Delhi NCR](ev-motorcycle-survey/) | Survey and statistics | Battery durability, not range, is the trust gap holding back EV motorcycle buyers |

## More projects

| Project | Kind | Result |
|---|---|---|
| [Used car resale price](car-price-regression/) | Linear regression (OLS) | Full model R² 0.786 on 2,095 listings; the final equation keeps only significant variables at R² 0.785. |
| [Edible oil sales drivers](oil-sales-regression/) | Linear regression with month effects | Volume, average price and month explain 86% of value sales (R² 0.856, adjusted 0.855) across 2,000 store-months. |
| [E-commerce items per order](ecommerce-items-mmm/) | Linear regression with VIF checks | R² 0.843 (adjusted 0.822) on 150 customers, with every VIF below 3.5. Apparel, footwear, basket value and exchanges raise item count; home products lower it. |
| [Happiness survey](happiness-survey/) | Decision trees, ANOVA, t-tests | 97 respondents. Decision trees with Mann-Whitney tests at each split, permutation and bootstrap checks, one-way ANOVA with Tukey HSD by generation, and Welch t-tests with Cohen's d by gender. |
| [Mall customer segments](mall-customer-segments/) | K-means clustering | Six segments chosen on the elbow and silhouette checks (silhouette about 0.43), with robustness tested at k = 4, 5 and 7. |
| [Car purchase attributes](car-attributes-pca/) | Principal component analysis | Two components explain 65% of the variance: practicality and cost of ownership, and performance and brand appeal. Safety and size are explained least. |
| [Monthly demand forecasting](demand-forecasting-excel/) | Time series forecasting | Autoregression had the lowest error (MAPE 4.2%), just ahead of Holt-Winters (4.4%). |

## Running the code

Python 3.10 or later. Install the libraries with `pip install -r requirements.txt`. The datasets are not part of this repository.

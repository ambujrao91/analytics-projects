# Analytics projects

Machine learning, statistics and analytics projects by Ambuj Singh Rao, MBA Analytics at SOIL Institute of Management. Each folder has a README with the business question, the result, the method and the judgement calls behind it.

Portfolio and written reports: see the links on my [LinkedIn](https://www.linkedin.com/in/ambujrao/).

| Project | Kind | Result |
|---|---|---|
| [Borrower revenue prediction](borrower-revenue/) | Prediction | Gradient boosting cut prediction error 54%: MAE Rs 7,341 against Rs 15,986 for a no-model baseline |
| [B2B SaaS churn early-warning model](saas-churn/) | Prediction | Calling the top 15% of the risk ranking reaches two thirds of churners; logistic regression AUC 0.916 |
| [Three classification problems with logistic regression](bank-fmcg-coupon-logit/) | Prediction | Picked cutoffs by business cost, not by accuracy: the default bank model was 90% accurate but caught only 18.5% of subscribers |
| [Estimating a dog's weight from a trait survey](pet-weight-regression/) | Prediction | Cut average error to 21.6 lbs from 30.2 lbs for a no-model guess |
| [Verve Wellness: The Loyalty Ledger](verve-loyalty-ledger/) | Segmentation | Top 5 finalist at IIM Bangalore's Data Beyond Boundaries; about Rs 56 of customer lifetime value gained per Rs 1 of offer spend |
| [Quick commerce and dog breed segmentation](quick-commerce-kmeans/) | Segmentation | City and platform, not basket or payment method, decide which kind of order a quick-commerce delivery becomes |
| [Electric motorcycles in Delhi NCR](ev-motorcycle-survey/) | Survey and statistics | Battery durability, not range, is the trust gap holding back EV motorcycle buyers |

## Running the code

Python 3.10 or later. Install the libraries with `pip install -r requirements.txt`. The datasets are not part of this repository.

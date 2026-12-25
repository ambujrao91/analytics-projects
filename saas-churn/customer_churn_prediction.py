# Customer churn prediction: which active customers of a B2B invoicing SaaS will churn in the next 90 days.
# Cleaning, chi-square and correlation checks, logistic regression, decision tree, random forest and naive Bayes,
# feature engineering, the final logistic model with odds ratios, and the early-warning list.
# Exported from a Jupyter notebook; run the cells in order. Data file: data/raw/saas_churn_raw.xlsx


# # Predicting Customer Churn using Classification Models

# ## 1. Business Problem
#
# A mid-sized Indian B2B SaaS company sells a cloud-based invoicing and accounts receivable tool to small and
# mid-sized businesses on monthly and annual plans. Every quarter a meaningful share of paying customers cancel
# or do not renew, which eats into recurring revenue and makes growth expensive. The small customer success team
# acts only when a customer asks to cancel. The warning signs (falling usage, unused seats, failed payments,
# unresolved tickets) are visible weeks earlier, but nobody tracks them in a systematic way.

# ## 2. Objective
#
# To predict **whether an active paying customer will churn in the next 90 days**, find the factors that drive
# churn, and turn them into business strategies for customer success, product and pricing.
#
# **Dependent variable (Y):** `churned_90d` = 1 if the customer cancelled, did not renew, or stopped paying for
# 30+ days in the 90 days after the snapshot date, otherwise 0. It is a categorical (Yes/No) variable, so this
# is a classification problem.
#
# **Snapshot date:** 1 April 2026. Every X describes the customer up to this date (mostly the last 30 or 90
# days). Nothing that happens after the snapshot is used, and `churned_90d` is never used to build an X.
#
# ### Independent variables (X) and expected effect on churn
#
# `+` means the variable is expected to **raise** the chance of churn, `−` means it is expected to **lower** it.
#
# | Variable | Meaning | Expected effect on churn | Reason |
# |---|---|---|---|
# | company_size | Employee band: 1-10 / 11-50 / 51-200 / 201-500 | smaller + | less to lose by switching,
# tighter budgets |
# | industry | Trading/Distribution, Manufacturing, Services, Retail, IT | no clear direction | retail and
# trading invoice less in off-season, which can look like falling usage |
# | city_tier | Tier 1 / 2 / 3 city | none expected | no clear business reason |
# | acquisition_channel | Organic, Paid Search, Social Ads, CA/Partner Referral, Marketplace, Outbound Sales |
# Referral −, Social Ads and Paid Search + | referred customers usually fit the product better |
# | plan_tier | Basic / Standard / Premium | Basic + | price-sensitive, fewer features to hold them |
# | billing_cycle | Monthly / Annual | Monthly + | a monthly customer can leave at any month end |
# | days_to_next_renewal | Days from the snapshot to the next renewal | − | the renewal is the decision point,
# so a near renewal is riskier |
# | seats_purchased | User licences paid for | − | larger accounts are more embedded |
# | monthly_recurring_revenue | Subscription value per month (₹) | − (small) | bigger accounts are usually more
# committed |
# | annual_contract_value | Contract value per year (₹) | − (small) | about 12 × MRR, so it repeats MRR |
# | discount_at_signup_pct | Discount given at signup (%) | + | customers won with a big discount are less
# committed |
# | price_increase_last_6m | 1 if price was raised in the last 6 months | + | a direct cost shock |
# | autopay_enabled | 1 if a card or UPI AutoPay mandate is active | − | no manual payment step that can lapse |
# | failed_payments_last_90d | Failed payment attempts in the last 90 days | + | leads straight to involuntary
# churn |
# | active_users_last_30d | Users active in the last 30 days | − | the product is in daily use |
# | invoices_last_30d | Invoices created in the last 30 days | − | current usage |
# | invoices_monthly_avg_prior_60d | Average monthly invoices in the 60 days before that | − | past usage |
# | days_since_last_login | Days since any user last logged in | + | the account is going quiet |
# | total_logins_last_90d | Logins across all users in the last 90 days | − | engagement |
# | features_used_count | Features used in the last 90 days (out of 12) | − | deeper adoption is harder to
# replace |
# | integration_connected | 1 if Tally / bank / payment gateway is connected | − | switching would break the
# integration |
# | mobile_app_active | 1 if the mobile app was used in the last 30 days | − | engagement |
# | support_tickets_last_90d | Tickets raised in the last 90 days | U-shaped | none can mean a silent,
# disengaged customer; many means a frustrated one |
# | unresolved_tickets | Tickets still open at the snapshot | + | problems that are not fixed |
# | avg_resolution_hours | Average time to resolve a ticket | + | slow support |
# | last_nps_score | Latest NPS score (0 to 10) | − | satisfaction |
# | onboarding_completed | 1 if guided onboarding was completed | − | the customer was set up properly |
# | csm_assigned | 1 if a customer success manager is assigned | − | someone is watching the account |
# | signup_browser | Browser used at signup | none expected | no business reason, kept as a check on our
# screening |
# | tenure_months | Months since signup (made from `signup_date`) | − (highest risk in the first months) | new
# customers have not yet seen the value |
#
# `customer_id` is an identifier and is not used as X. `signup_date` is used only to work out `tenure_months`.
import pandas as pd
import numpy as np

# ## 3. Importing the data
ch=pd.read_excel(r"data/raw/saas_churn_raw.xlsx",sheet_name="customers")
ch.shape
ch.head()
ch.info()

# ## 4. Data Cleaning

# ### 4.1 Missing values
ch.isna().sum()

# ### 4.2 Duplicate rows
ch.duplicated().sum()
ch=ch.drop_duplicates()  # removing exact duplicate rows #
ch.shape

# ### 4.3 Rows with no Y value
ch["churned_90d"].isna().sum()
ch=ch.dropna(subset=["churned_90d"])  # a row without Y cannot be used to train or test the model #
ch.shape

# ### 4.4 monthly_recurring_revenue is stored as text
#
# Some values have `Rs`, `₹` or commas, so Python reads the whole column as text.
mrr_text=ch["monthly_recurring_revenue"].astype(str).str.contains("Rs|₹|,",na=False)
ch.loc[mrr_text,"monthly_recurring_revenue"].head()
mrr_text.sum()
ch["monthly_recurring_revenue"]=ch["monthly_recurring_revenue"].astype(str).str.replace("Rs","").str.replace("₹","").str.replace(",","").str.strip()
ch["monthly_recurring_revenue"]=pd.to_numeric(ch["monthly_recurring_revenue"],errors="coerce")  # the blank cells stay blank (NaN) #
ch["monthly_recurring_revenue"].isna().sum()  # same as the blanks in 4.1, so no value was lost in the conversion #
ch["monthly_recurring_revenue"].describe()

# ### 4.5 Same category written in different ways
ch["billing_cycle"].value_counts()
ch["billing_cycle"]=ch["billing_cycle"].str.strip().str.lower()  # remove extra spaces and make everything lower case #
d1={"monthly":"Monthly","mthly":"Monthly","annual":"Annual","yearly":"Annual"}
ch["billing_cycle"]=ch["billing_cycle"].map(d1)
ch["billing_cycle"].value_counts()
ch["plan_tier"].value_counts()
ch["plan_tier"]=ch["plan_tier"].str.strip().str.lower()
d2={"basic":"Basic","standard":"Standard","std":"Standard","premium":"Premium"}
ch["plan_tier"]=ch["plan_tier"].map(d2)
ch["plan_tier"].value_counts()
ch["company_size"].value_counts()
ch["company_size"]=ch["company_size"].str.strip().str.lower()
d3={"1-10":"1-10","01-10":"1-10","1 to 10":"1-10",
    "11-50":"11-50","11 to 50":"11-50",
    "51-200":"51-200","51 to 200":"51-200",
    "201-500":"201-500","201 to 500":"201-500"}
ch["company_size"]=ch["company_size"].map(d3)
ch["company_size"].value_counts()
ch["city_tier"].value_counts()
ch["city_tier"]=ch["city_tier"].str.strip().str.lower()
d4={"tier 1":"Tier 1","tier1":"Tier 1","t1":"Tier 1","tier-1":"Tier 1",
    "tier 2":"Tier 2","tier2":"Tier 2","t2":"Tier 2","tier-2":"Tier 2",
    "tier 3":"Tier 3","tier3":"Tier 3","t3":"Tier 3","tier-3":"Tier 3"}
ch["city_tier"]=ch["city_tier"].map(d4)
ch["city_tier"].value_counts()
ch["industry"].value_counts()
ch["industry"]=ch["industry"].str.strip().str.lower()
d5={"trading/distribution":"Trading/Distribution","trading":"Trading/Distribution","distribution":"Trading/Distribution",
    "manufacturing":"Manufacturing","mfg":"Manufacturing",
    "services":"Services","retail":"Retail","it":"IT","it services":"IT"}
ch["industry"]=ch["industry"].map(d5)
ch["industry"].value_counts()
ch["acquisition_channel"].value_counts()
ch["acquisition_channel"]=ch["acquisition_channel"].str.strip().str.lower()
d6={"organic":"Organic",
    "paid search":"Paid Search","google ads":"Paid Search",
    "social ads":"Social Ads","meta ads":"Social Ads",
    "ca/partner referral":"CA/Partner Referral","partner referral":"CA/Partner Referral","partner":"CA/Partner Referral","ca referral":"CA/Partner Referral",
    "marketplace":"Marketplace",
    "outbound sales":"Outbound Sales","outbound":"Outbound Sales"}
ch["acquisition_channel"]=ch["acquisition_channel"].map(d6)
ch["acquisition_channel"].value_counts()
ch[["billing_cycle","plan_tier","company_size","city_tier","industry","acquisition_channel"]].isna().sum()  # only the original blanks remain, every spelling was mapped #

# ### 4.6 Yes/No columns written in different ways
#
# The six Yes/No columns and the target mix `Yes`, `Y`, `1`, `TRUE` (and the matching No values) in upper and
# lower case. One dictionary turns all of them into 1 and 0.
ch["autopay_enabled"].value_counts()
d7={"yes":1,"y":1,"1":1,"true":1,"no":0,"n":0,"0":0,"false":0}
yes_no=["price_increase_last_6m","autopay_enabled","integration_connected","mobile_app_active","onboarding_completed","csm_assigned","churned_90d"]
for col in yes_no:
    ch[col]=ch[col].astype(str).str.strip().str.lower().map(d7)
ch[yes_no].isna().sum()  # 0 everywhere, so every value was mapped #
ch["churned_90d"].value_counts()
ch["churned_90d"].mean()  # churn rate #

# ### 4.7 signup_date has mixed formats, and tenure_months
#
# Dates appear as `2024-11-08`, `08/11/2024`, `08-11-2024` and `Nov 08, 2024`. Each format is read separately
# and the results are combined.
ch["signup_date"].head(10)
s=ch["signup_date"].astype(str).str.strip()
d_iso=pd.to_datetime(s,format="%Y-%m-%d",errors="coerce")
d_slash=pd.to_datetime(s,format="%d/%m/%Y",errors="coerce")
d_dash=pd.to_datetime(s,format="%d-%m-%Y",errors="coerce")
d_text=pd.to_datetime(s,format="%b %d, %Y",errors="coerce")
ch["signup_date"]=d_iso.fillna(d_slash).fillna(d_dash).fillna(d_text)
ch["signup_date"].isna().sum()  # 0, so every date was read #
snapshot=pd.Timestamp("2026-04-01")
ch["tenure_months"]=((snapshot-ch["signup_date"]).dt.days/30.44).round().astype(int)  # 30.44 = average days in a month #
ch["tenure_months"].describe()

# ### 4.8 Impossible values
ch[["discount_at_signup_pct","last_nps_score","days_since_last_login","features_used_count"]].describe()
(ch["active_users_last_30d"]>ch["seats_purchased"]).sum()  # more active users than seats paid for #

# - `discount_at_signup_pct` has values like -10 and 150. A discount must be between 0 and 100%, so anything
# outside is treated as missing.
# - `last_nps_score` must be between 0 and 10. Values like -1, 11 and 15 are treated as missing. We cannot tell
# what these customers really answered.
# - `days_since_last_login` has negative values, which is impossible, so they are treated as missing.
# - `features_used_count` is out of 12 features, so values like 25 and 40 are treated as missing.
# - `active_users_last_30d` is higher than `seats_purchased` for a few customers. Only paid seats can log in, so
# it is capped at the number of seats.
ch.loc[(ch["discount_at_signup_pct"]<0)|(ch["discount_at_signup_pct"]>100),"discount_at_signup_pct"]=np.nan
ch.loc[(ch["last_nps_score"]<0)|(ch["last_nps_score"]>10),"last_nps_score"]=np.nan
ch.loc[ch["days_since_last_login"]<0,"days_since_last_login"]=np.nan
ch.loc[ch["features_used_count"]>12,"features_used_count"]=np.nan
ch.loc[ch["active_users_last_30d"]>ch["seats_purchased"],"active_users_last_30d"]=ch["seats_purchased"]
ch[["discount_at_signup_pct","last_nps_score","days_since_last_login","features_used_count"]].describe()

# ### 4.9 Blanks that have a meaning
#
# Two columns are blank for a reason, as the data dictionary says, so they should not be filled like ordinary
# missing values.
#
# - `avg_resolution_hours` is blank when the customer raised **no tickets**. There was nothing to resolve, so we
# set it to 0 for these customers. A blank for a customer who did raise tickets is a real missing value and is
# filled later.
# - `last_nps_score` is blank when the customer **did not answer the survey**. Not answering may itself say
# something about the customer, so we keep this information and turn it into a flag (`nps_missing`) in the
# feature engineering section.
pd.crosstab(ch["support_tickets_last_90d"]==0,ch["avg_resolution_hours"].isna(),rownames=["no tickets"],colnames=["resolution blank"])
ch.loc[ch["support_tickets_last_90d"]==0,"avg_resolution_hours"]=0  # no ticket, so no time spent waiting #
ch["last_nps_score"].isna().sum()  # customers with no NPS answer #

# ### 4.10 Dropping columns that are not predictors
ch=ch.drop(["customer_id","signup_date"],axis=1)
ch.shape
ch.info()

# After cleaning: **1,972 customers** (from 2,000), **324 churners, a churn rate of 16.4%**. All categories are
# consistent and every Yes/No column is 1 or 0.
#
# The blanks that are left (MRR 20, discount 64, days since login 44, features used 46, resolution hours 17, NPS
# 664, industry 30, city tier 30) are dealt with in Section 6, using the training rows only.

# ## 5. Checking each X against Y

# All checks in this section use only the **training rows (80%)**. The test rows (20%) are kept aside until the
# final AUC, so they have no say in which variables we keep. The split is **stratified** on churn, because
# churners are only about 16% of customers and we want the same share in both parts. The same `test_size`,
# `random_state` and `stratify` are used again in Section 6, so the models train on exactly these rows.
from sklearn.model_selection import train_test_split
ch_train,ch_test=train_test_split(ch,test_size=0.2,random_state=42,stratify=ch["churned_90d"])
ch_train.shape
ch_test.shape
ch_train["churned_90d"].mean(),ch_test["churned_90d"].mean()  # same churn rate in both parts #

# ### 5.1 Churn rate by each categorical X, with a chi-square test
cat_cols=["company_size","industry","city_tier","acquisition_channel","plan_tier","billing_cycle","signup_browser"]
bin_cols=["price_increase_last_6m","autopay_enabled","integration_connected","mobile_app_active","onboarding_completed","csm_assigned"]
for col in cat_cols+bin_cols:
    print(ch_train.groupby(col)["churned_90d"].agg(["count","mean"]).round(3),"\n")

# The chi-square test checks whether the churn rate really differs across the groups of each X, or whether the
# differences could be chance.
from scipy.stats import chi2_contingency
chi=[]
for col in cat_cols+bin_cols:
    t=pd.crosstab(ch_train[col],ch_train["churned_90d"])
    chi.append([col,chi2_contingency(t)[1]])
chi=pd.DataFrame(chi,columns=["Variable","p-value"]).sort_values("p-value")
chi["Significance"]=pd.cut(chi["p-value"],bins=[0,0.001,0.01,0.05,1],labels=["***","**","*",""],include_lowest=True)
chi

# - `billing_cycle`, `autopay_enabled`, `company_size`, `acquisition_channel`, `integration_connected`,
# `onboarding_completed`, `plan_tier` and `mobile_app_active` all show a real difference in churn rate. The
# biggest gap is billing: **24.3% of monthly customers churn against 3.5% of annual customers** (training rows).
# - `price_increase_last_6m` (p = 0.09) and `csm_assigned` (p = 0.23) are not significant on their own.
# - `industry` (p = 0.55), `city_tier` (p = 0.61) and `signup_browser` (p = 0.98) make no difference to churn.
# We expected this for city tier and browser.

# ### 5.2 Correlation of numeric X with Y
num_cols=["tenure_months","days_to_next_renewal","seats_purchased","monthly_recurring_revenue","annual_contract_value",
          "discount_at_signup_pct","failed_payments_last_90d","active_users_last_30d","invoices_last_30d",
          "invoices_monthly_avg_prior_60d","days_since_last_login","total_logins_last_90d","features_used_count",
          "support_tickets_last_90d","unresolved_tickets","avg_resolution_hours","last_nps_score"]
ch_train[num_cols+["churned_90d"]].corr()["churned_90d"].sort_values()

# - The strongest links are a **nearer renewal** (−0.24), **more failed payments** (+0.21), **fewer features
# used** (−0.19), **fewer invoices in the last 30 days** (−0.16), **more days since the last login** (+0.14), a
# **lower NPS** (−0.14) and fewer logins and active users (−0.14 each). All are in the direction we expected.
# - The correlations are modest because Y only takes the values 0 and 1, and several drivers matter most in
# combination. The full logistic regression in 5.3 checks each X with the others held constant.
# - `support_tickets_last_90d` is weak (+0.08). This fits our expected U-shape: if both very few and very many
# tickets are risky, a straight-line correlation cannot see it. Section 12 checks this with ticket bands.
# - `avg_resolution_hours` is **negative** (−0.07), the opposite of our expectation. This comes from Section
# 4.9: we set it to 0 for customers with no tickets, and those silent customers churn more, so this column
# partly stands in for "raised no tickets".
# - `discount_at_signup_pct` is close to zero (+0.03). We expected a big discount to matter mainly for new
# customers, which is tested in Section 12.
ch_train[["monthly_recurring_revenue","annual_contract_value"]].corr()  # ACV is about 12 x MRR #

# `monthly_recurring_revenue` and `annual_contract_value` have a correlation of 0.9999: ACV is simply about 12 ×
# MRR, so the two columns carry the same information. We keep MRR and drop ACV.

# ### 5.3 Full logistic regression with all X (statistical model)
#
# statsmodels gives the p-value of each X once all the others are in the model. For this check only, blanks are
# filled with the training median (numbers) or most common value (categories).
import statsmodels.api as sm
from statsmodels.formula.api import logit
tr=ch_train.copy()
tr[num_cols]=tr[num_cols].fillna(tr[num_cols].median())
for c in ["industry","city_tier"]:
    tr[c]=tr[c].fillna(tr[c].mode()[0])
logit_all=logit("churned_90d ~ C(company_size)+C(industry)+C(city_tier)+C(acquisition_channel)+C(plan_tier)+C(billing_cycle)+C(signup_browser)+"
                +"+".join(bin_cols+num_cols),data=tr).fit(maxiter=200)
logit_all.summary()

# ### Significance stars and odds ratios
#
# statsmodels shows p-values but not stars, so we add them: `***` p < 0.001, `**` p < 0.01, `*` p < 0.05, blank
# = not significant. The odds ratio is `exp(coefficient)`: above 1 raises the odds of churn, below 1 lowers
# them.
sig=pd.DataFrame({"Coefficient":logit_all.params,"Odds ratio":np.exp(logit_all.params),"p-value":logit_all.pvalues})
sig["Significance"]=pd.cut(sig["p-value"],bins=[0,0.001,0.01,0.05,1],labels=["***","**","*",""],include_lowest=True)
sig.round(4)
logit_all.prsquared  # McFadden pseudo R-squared #

# McFadden pseudo R² = 0.31. Points compared with the hypothesis table:
#
# - **Raise churn, as expected:** monthly billing (odds ratio 2.53, `*`), each failed payment (1.85, `***`), a
# price increase (1.84, `**`), more days since the last login (`***`), fewer features used (`***`), shorter
# tenure (`***`) and a nearer renewal (`**`).
# - **Lower churn, as expected:** AutoPay (0.59, `**`) and the mobile app (0.70, `*`). Customers with 11-50
# employees churn less than those with 1-10 (0.39, `***`).
# - **Channels, as expected:** compared with CA/Partner Referral (the reference group), Social Ads (3.21,
# `***`), Marketplace (3.16, `***`) and Paid Search (2.34, `**`) customers churn more.
# - `invoices_last_30d` is negative and `invoices_monthly_avg_prior_60d` is positive, both `***`. Read together:
# for the same past usage, a customer who is invoicing less this month is riskier. This is the usage trend,
# which Section 12 builds as one variable.
# - `support_tickets_last_90d` turns positive (`***`) once the other X are in, and `avg_resolution_hours` is
# negative for the reason given in 5.2.
# - **Not significant:** industry, city tier, browser, plan tier, MRR, ACV, discount, active users, total
# logins, integration, onboarding, CSM, unresolved tickets and the NPS score. NPS is not significant here partly
# because the 664 blanks were filled with the median; Section 12 gives non-response its own flag.
#
# ### Keep or drop
#
# | Variable | Decision | Reason |
# |---|---|---|
# | signup_browser | Drop | no effect in any check, as expected |
# | city_tier | Drop | no effect in any check, as expected |
# | industry | Drop | no effect in the chi-square test or the full logit; we expected no clear direction |
# | annual_contract_value | Drop | repeats MRR (correlation 0.9999) |
# | all other X | Keep | significant in at least one check, or a clear business reason (plan tier, CSM,
# integration, onboarding) |

# ## 6. Building X and y

# Following Section 5, we drop `signup_browser`, `city_tier`, `industry` and `annual_contract_value`. **All four
# models use this same X and the same split.** Dummies are made for the four remaining categorical columns.
ch1=ch.drop(["signup_browser","city_tier","industry","annual_contract_value"],axis=1)
ch1.shape
ch_cat=ch1[["company_size","acquisition_channel","plan_tier","billing_cycle"]]
dummies=pd.get_dummies(ch_cat,dtype=int)
dummies.head()
ch_num=ch1.drop(ch_cat.columns,axis=1)
ch_num.head()
ch2=pd.concat([dummies,ch_num],axis=1)
ch2.shape
x=ch2.drop("churned_90d",axis=1)
x.shape
y=ch2["churned_90d"]
y.shape
import sklearn
from sklearn import set_config
set_config(display="text")  # show fitted models as plain text, so the output looks the same on any computer #
xtrain,xtest,ytrain,ytest=train_test_split(x,y,test_size=0.2,random_state=42,stratify=y)
xtrain.shape
ytrain.shape
xtest.shape
ytest.shape
(xtrain.index.sort_values()==ch_train.index.sort_values()).all()  # True = same training rows as in Section 5 #
ytrain.mean(),ytest.mean()

# ### Filling the remaining blanks
#
# The remaining blanks are filled with the **median of the training rows**, and the same values are used for the
# test rows. If we took the median of all rows, the test rows would have a small say in the training data.
xtrain.isna().sum()[xtrain.isna().sum()>0]
med=xtrain.median()
xtrain=xtrain.fillna(med)
xtest=xtest.fillna(med)
xtrain.isna().sum().sum(),xtest.isna().sum().sum()

# ### Baseline
#
# A model that predicts "no churn" for everyone is already right for most customers, because only about 16%
# churn. This is why we choose the model on **AUC** and not on accuracy. `r_prob` is the random-guess line: it
# gives every customer the same score, so its AUC is 0.5.
from sklearn.metrics import confusion_matrix
from sklearn.metrics import roc_curve, auc
from sklearn.metrics import roc_auc_score
import matplotlib.pyplot as plt
r_prob=[0 for _ in range(len(ytest))]
r_auc=roc_auc_score(ytest,r_prob)
r_auc
base_acc_train=(ytrain==0).mean()
base_acc_test=(ytest==0).mean()
base_acc_train,base_acc_test
def plot_roc_curve(fpr,tpr):
 plt.plot(fpr,tpr,marker=".")
 plt.xlabel("False Positive")
 plt.ylabel("True Positive Rate")
 plt.title("ROC Curve")
 plt.show()

# ## 7. Logistic Regression
#
# Our X are on very different scales (MRR in thousands of rupees, flags of 0 and 1), and Logistic Regression
# does not converge on raw values like these. So we scale every X with `StandardScaler`, which learns the mean
# and spread from the **training rows only**. `max_iter=1000` gives the solver enough steps to converge.
from sklearn import linear_model
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
sc=StandardScaler()
sc=sc.fit(xtrain)  # mean and spread learnt from the training rows only #
xtrain_s=sc.transform(xtrain)
xtest_s=sc.transform(xtest)
log_reg=LogisticRegression(max_iter=1000,random_state=42)
log_reg.fit(xtrain_s,ytrain)
y_pred=log_reg.predict(xtest_s)
y_pred
log_reg.score(xtrain_s,ytrain)
log_reg.score(xtest_s,ytest)
import sklearn.metrics as metrics
cm_lr=confusion_matrix(ytest,y_pred)
cm_lr
print("Coefficients:",log_reg.coef_)
print("Intercept:",log_reg.intercept_)
lr_prob=log_reg.predict_proba(xtest_s)
lr_prob1=lr_prob[:,1]
lr_auc=roc_auc_score(ytest,lr_prob1)
lr_auc
lr_fpr, lr_tpr,_=roc_curve(ytest,lr_prob1)
plot_roc_curve(lr_fpr,lr_tpr)

# - Test AUC **0.900** and test accuracy 89.1%, against 83.5% for the baseline.
# - At the default cut-off of 0.5, the model flags 30 customers, and 26 of them really churned. But it misses 39
# of the 65 churners. Accuracy hides this; AUC looks at how well the model ranks every customer, not just at one
# cut-off.

# ## 8. Decision Tree
from sklearn import tree
from sklearn.tree import DecisionTreeClassifier
dt=DecisionTreeClassifier(random_state=42)
dt=dt.fit(xtrain,ytrain)
y_pred_dt=dt.predict(xtest)
y_pred_dt

# The full tree is very large, so we print and draw only the top 3 levels to read the first splits.
text_form=tree.export_text(dt,feature_names=list(x.columns),max_depth=3)
print(text_form)
from sklearn.tree import plot_tree
plt.figure(figsize=(20, 10))
plot_tree(
    dt,
    feature_names=list(x.columns),
    class_names=[str(c) for c in dt.classes_],
    filled=True,        # colour boxes by predicted class
    rounded=True,
    impurity=False,     # hide gini values to reduce clutter
    proportion=True,    # show class percentages instead of counts
    max_depth=3,
    fontsize=11
)
plt.savefig(r"..\outputs\decision_tree.png", dpi=150, bbox_inches="tight")
plt.show()
dt.score(xtrain,ytrain)
dt.score(xtest,ytest)
cm_dt=confusion_matrix(ytest,y_pred_dt)
cm_dt
x.columns
features_dt=pd.DataFrame(dt.feature_importances_,index=x.columns,columns=["Importance"])
features_dt.sort_values("Importance",ascending=False).head(10)
dt_prob= dt.predict_proba(xtest)
dt_prob1=dt_prob[:,1]
dt_auc=roc_auc_score(ytest,dt_prob1)
dt_auc
dt_fpr, dt_tpr,_=roc_curve(ytest,dt_prob1)
plot_roc_curve(dt_fpr,dt_tpr)

# - The tree gets every training customer right (train accuracy 1.0), but its test AUC is only **0.624** and its
# test accuracy (80.5%) is below the baseline.
# - A fully grown tree keeps splitting until every box is pure, so it memorises the training rows instead of
# learning a pattern that holds for new customers. This is overfitting.

# ## 9. Random Forest
#
# **OOB (out-of-bag) score:** each tree is trained on a random sample of the training rows. The rows a tree did
# not see are used to test it, which gives a built-in accuracy check without touching the test set.
from sklearn.ensemble import RandomForestClassifier
rf=RandomForestClassifier(max_features=9,n_estimators=120,oob_score=True,random_state=42)
rf=rf.fit(xtrain,ytrain)
rf.oob_score_
y_pred_rf=rf.predict(xtest)
rf
rf.score(xtrain,ytrain)
rf.score(xtest,ytest)
cm_rf=confusion_matrix(ytest,y_pred_rf)
cm_rf
x.columns
features_rf=pd.DataFrame(rf.feature_importances_,index=x.columns,columns=["Importance"])
features_rf.sort_values("Importance",ascending=False).head(10)
rf_prob= rf.predict_proba(xtest)
rf_prob1=rf_prob[:,1]
rf_auc=roc_auc_score(ytest,rf_prob1)
rf_auc
rf_fpr, rf_tpr,_=roc_curve(ytest,rf_prob1)
plot_roc_curve(rf_fpr,rf_tpr)
from matplotlib import pyplot as plt
plt.rcParams.update({"figure.figsize":(6,6)})
plt.rcParams.update({"font.size":12})
top=features_rf.sort_values("Importance").tail(15)  # the 15 most important, so the names can be read #
plt.barh(top.index, top["Importance"])
plt.title("Random Forest: top 15 feature importances")
plt.savefig(r"..\outputs\random_forest_importance.png", dpi=150, bbox_inches="tight")
plt.show()

# - Averaging 120 trees fixes most of the single tree's problem: test AUC **0.846**, OOB accuracy 86.6%.
# - Train accuracy is still 1.0, because each tree still memorises its own sample, but the average of many trees
# generalises much better.
# - The forest ranks usage and support variables highest: invoices in the last 30 days, support tickets, days to
# renewal and logins.

# ## 10. Naive Bayes
#
# Our X are already numbers (counts, amounts and 0/1 flags), so `GaussianNB` can use them directly.
from sklearn import naive_bayes
from sklearn.naive_bayes import GaussianNB
nb=GaussianNB()
nb=nb.fit(xtrain,ytrain)
nb
y_pred_nb=nb.predict(xtest)
nb.score(xtrain,ytrain)
nb.score(xtest,ytest)
cm_nb=confusion_matrix(ytest,y_pred_nb)
cm_nb
nb_prob= nb.predict_proba(xtest)
nb_prob1=nb_prob[:,1]
nb_auc=roc_auc_score(ytest,nb_prob1)
nb_auc
nb_fpr, nb_tpr,_=roc_curve(ytest,nb_prob1)
plot_roc_curve(nb_fpr,nb_tpr)

# - Naive Bayes has the lowest accuracy (70.6%, below the 83.5% baseline) but a test AUC of **0.853**.
# - It flags 165 customers as churners. It catches 57 of the 65 real churners, but with 108 false alarms.
# - GaussianNB treats each X as a normal curve and ignores how the X relate to each other, which pushes its
# probabilities to the extremes. The order in which it ranks customers is still useful, so its AUC is reasonable
# even though its accuracy is poor. This is a good example of why the project chooses on AUC and not on
# accuracy.

# ## 11. Comparing all the models
#
# All models use the same X and the same test rows. Test AUC decides the best model.
result=pd.DataFrame({"Model":["Baseline (always 'no churn')","Logistic Regression","Decision Tree","Random Forest","Naive Bayes"],
                     "Version":"v1",
                     "Train accuracy":[base_acc_train,log_reg.score(xtrain_s,ytrain),dt.score(xtrain,ytrain),rf.score(xtrain,ytrain),nb.score(xtrain,ytrain)],
                     "Test accuracy":[base_acc_test,log_reg.score(xtest_s,ytest),dt.score(xtest,ytest),rf.score(xtest,ytest),nb.score(xtest,ytest)],
                     "Test AUC":[r_auc,lr_auc,dt_auc,rf_auc,nb_auc]})
result.round(4)
r_fpr, r_tpr,_=roc_curve(ytest,r_prob)
plt.figure(figsize=(7,7))
plt.plot(lr_fpr,lr_tpr,label="Logistic Regression (AUC = %0.3f)" % lr_auc)
plt.plot(dt_fpr,dt_tpr,label="Decision Tree (AUC = %0.3f)" % dt_auc)
plt.plot(rf_fpr,rf_tpr,label="Random Forest (AUC = %0.3f)" % rf_auc)
plt.plot(nb_fpr,nb_tpr,label="Naive Bayes (AUC = %0.3f)" % nb_auc)
plt.plot(r_fpr,r_tpr,linestyle="--",color="grey",label="Random guess (AUC = %0.3f)" % r_auc)
plt.xlabel("False Positive Rate")
plt.ylabel("True Positive Rate")
plt.title("ROC curves: all four models (v1)")
plt.legend(loc="lower right")
plt.savefig(r"..\outputs\roc_all_models.png", dpi=150, bbox_inches="tight")
plt.show()

# - **Logistic Regression has the highest test AUC (0.900).** Naive Bayes (0.853) and Random Forest (0.846) are
# next.
# - The Decision Tree is far behind (test AUC 0.624) and its accuracy is below the baseline: a clear case of
# overfitting.
# - Naive Bayes shows why accuracy is not used to choose: the worst accuracy, but the second best AUC.
#
# **Best model in version 1: Logistic Regression (test AUC 0.900).**

# ## 12. Feature engineering
#
# New variables from the hypothesis table in Section 2, made **only from X** (Y is never used):
#
# - **usage_trend** = `invoices_last_30d` ÷ `invoices_monthly_avg_prior_60d`. Below 1 means the customer is
# invoicing less than before. A falling trend is a warning sign that the raw counts cannot show, because a small
# business with 20 invoices may be perfectly healthy.
# - **seat_utilisation** = `active_users_last_30d` ÷ `seats_purchased`, the share of paid seats actually in use.
# - **nps_missing** = 1 if the customer did not answer the NPS survey (Section 4.9).
# - **annual_renewal_90d** = 1 for an annual customer whose renewal falls inside the 90-day window. Annual
# customers are only free to leave at renewal.
# - **monthly_no_autopay** = 1 for a monthly customer without AutoPay: no lock-in and a manual payment every
# month.
# - **high_discount_new** = 1 if the signup discount was 25% or more and the customer is still in the first 6
# months.
# - **Tenure bands** (0-3, 4-6, 7-12, 13-24, 25+ months), because risk is expected to be highest in the first
# months and not to fall in a straight line.
# - **Ticket bands** (0, 1-3, 4+ tickets), because we expect a U-shape: no tickets and many tickets both risky.
#
# They are added to the same X as Section 6, and the split is the same.
ch3=ch2.copy()
ch3.insert(0,"usage_trend",ch3["invoices_last_30d"]/ch3["invoices_monthly_avg_prior_60d"])
ch3.insert(1,"seat_utilisation",ch3["active_users_last_30d"]/ch3["seats_purchased"])
ch3.insert(2,"nps_missing",ch3["last_nps_score"].isna().astype(int))
ch3.insert(3,"annual_renewal_90d",((ch3["billing_cycle_Annual"]==1)&(ch3["days_to_next_renewal"]<=90)).astype(int))
ch3.insert(4,"monthly_no_autopay",((ch3["billing_cycle_Monthly"]==1)&(ch3["autopay_enabled"]==0)).astype(int))
ch3.insert(5,"high_discount_new",((ch3["discount_at_signup_pct"]>=25)&(ch3["tenure_months"]<=6)).astype(int))
tenure_band=pd.cut(ch3["tenure_months"],bins=[-1,3,6,12,24,1000],labels=["0-3","4-6","7-12","13-24","25+"])
ticket_band=pd.cut(ch3["support_tickets_last_90d"],bins=[-1,0,3,1000],labels=["0","1-3","4+"])
bands=pd.concat([pd.get_dummies(tenure_band,prefix="tenure",dtype=int),pd.get_dummies(ticket_band,prefix="tickets",dtype=int)],axis=1)
ch3=pd.concat([bands,ch3],axis=1)
ch3.shape
ch3.head()

# A first look at the new variables, on the **training rows only**:
tr3=ch3.loc[ch_train.index]
for col in ["nps_missing","monthly_no_autopay","annual_renewal_90d","high_discount_new"]:
    print(tr3.groupby(col)["churned_90d"].agg(["count","mean"]).round(3),"\n")
tr3.groupby(ticket_band.loc[ch_train.index],observed=True)["churned_90d"].agg(["count","mean"]).round(3)
tr3.groupby(tenure_band.loc[ch_train.index],observed=True)["churned_90d"].agg(["count","mean"]).round(3)
tr3.groupby(pd.qcut(tr3["usage_trend"],4),observed=True)["churned_90d"].agg(["count","mean"]).round(3)  # usage_trend in 4 equal groups #

# - Customers who **did not answer the NPS survey** churn at 29.4%, against 9.9% for those who answered. Not
# answering is a strong warning sign in its own right.
# - **Monthly customers without AutoPay** churn at 32.7%, against 10.1% for everyone else.
# - A **big signup discount with less than 6 months of tenure**: 33.6% against 15.1%.
# - **Tickets show the U-shape we expected:** 23.1% churn with no tickets, 10.2% with 1-3 and 38.3% with 4 or
# more. The silent customer is not the happy one.
# - Churn falls steadily with **tenure**, from 25.6% in the first 3 months to 10.6% after 2 years.
# - The quarter of customers whose **invoicing dropped most** (usage_trend below 0.68) churn at 29.8%, against
# about 9% for customers whose usage held up.
# - `annual_renewal_90d` looks protective here (10.6% against 16.9%), but that compares annual customers at
# renewal with everyone, including monthly customers. Among annual customers (3.5% churn) the ones near renewal
# are clearly riskier. The model sees this together with billing cycle (Section 13).
x3=ch3.drop("churned_90d",axis=1)
y3=ch3["churned_90d"]
x3.shape
xtrain3,xtest3,ytrain3,ytest3=train_test_split(x3,y3,test_size=0.2,random_state=42,stratify=y3)  # same random_state and stratify, so same rows as before #
xtrain3.shape,xtest3.shape
(xtest3.index==xtest.index).all()  # True = same test rows as Section 6 #
med3=xtrain3.median()
xtrain3=xtrain3.fillna(med3)
xtest3=xtest3.fillna(med3)
xtrain3.isna().sum().sum(),xtest3.isna().sum().sum()

# ### 12.1 Logistic Regression with the new features
sc3=StandardScaler()
sc3=sc3.fit(xtrain3)
xtrain3_s=sc3.transform(xtrain3)
xtest3_s=sc3.transform(xtest3)
log_reg3=LogisticRegression(max_iter=1000,random_state=42)
log_reg3.fit(xtrain3_s,ytrain3)
y_pred_lr3=log_reg3.predict(xtest3_s)
log_reg3.score(xtrain3_s,ytrain3)
log_reg3.score(xtest3_s,ytest3)
cm_lr3=confusion_matrix(ytest3,y_pred_lr3)
cm_lr3
lr3_prob1=log_reg3.predict_proba(xtest3_s)[:,1]
lr3_auc=roc_auc_score(ytest3,lr3_prob1)
lr3_auc
lr3_fpr, lr3_tpr,_=roc_curve(ytest3,lr3_prob1)

# ### 12.2 Decision Tree with the new features
dt3=DecisionTreeClassifier(random_state=42)
dt3=dt3.fit(xtrain3,ytrain3)
y_pred_dt3=dt3.predict(xtest3)
dt3.score(xtrain3,ytrain3)
dt3.score(xtest3,ytest3)
cm_dt3=confusion_matrix(ytest3,y_pred_dt3)
cm_dt3
dt3_prob1=dt3.predict_proba(xtest3)[:,1]
dt3_auc=roc_auc_score(ytest3,dt3_prob1)
dt3_auc
dt3_fpr, dt3_tpr,_=roc_curve(ytest3,dt3_prob1)

# ### 12.3 Random Forest with the new features
rf3=RandomForestClassifier(max_features=9,n_estimators=120,oob_score=True,random_state=42)
rf3=rf3.fit(xtrain3,ytrain3)
rf3.oob_score_
y_pred_rf3=rf3.predict(xtest3)
rf3.score(xtrain3,ytrain3)
rf3.score(xtest3,ytest3)
cm_rf3=confusion_matrix(ytest3,y_pred_rf3)
cm_rf3
rf3_prob1=rf3.predict_proba(xtest3)[:,1]
rf3_auc=roc_auc_score(ytest3,rf3_prob1)
rf3_auc
rf3_fpr, rf3_tpr,_=roc_curve(ytest3,rf3_prob1)

# ### 12.4 Naive Bayes with the new features
nb3=GaussianNB()
nb3=nb3.fit(xtrain3,ytrain3)
y_pred_nb3=nb3.predict(xtest3)
nb3.score(xtrain3,ytrain3)
nb3.score(xtest3,ytest3)
cm_nb3=confusion_matrix(ytest3,y_pred_nb3)
cm_nb3
nb3_prob1=nb3.predict_proba(xtest3)[:,1]
nb3_auc=roc_auc_score(ytest3,nb3_prob1)
nb3_auc
nb3_fpr, nb3_tpr,_=roc_curve(ytest3,nb3_prob1)

# ### 12.5 Comparing all the models after feature engineering
result3=pd.DataFrame({"Model":["Logistic Regression","Decision Tree","Random Forest","Naive Bayes"],
                      "Version":"v2",
                      "Train accuracy":[log_reg3.score(xtrain3_s,ytrain3),dt3.score(xtrain3,ytrain3),rf3.score(xtrain3,ytrain3),nb3.score(xtrain3,ytrain3)],
                      "Test accuracy":[log_reg3.score(xtest3_s,ytest3),dt3.score(xtest3,ytest3),rf3.score(xtest3,ytest3),nb3.score(xtest3,ytest3)],
                      "Test AUC":[lr3_auc,dt3_auc,rf3_auc,nb3_auc]})
result_all=pd.concat([result,result3],ignore_index=True)
result_all.round(4)
plt.figure(figsize=(7,7))
plt.plot(lr3_fpr,lr3_tpr,label="Logistic Regression (AUC = %0.3f)" % lr3_auc)
plt.plot(dt3_fpr,dt3_tpr,label="Decision Tree (AUC = %0.3f)" % dt3_auc)
plt.plot(rf3_fpr,rf3_tpr,label="Random Forest (AUC = %0.3f)" % rf3_auc)
plt.plot(nb3_fpr,nb3_tpr,label="Naive Bayes (AUC = %0.3f)" % nb3_auc)
plt.plot(r_fpr,r_tpr,linestyle="--",color="grey",label="Random guess (AUC = %0.3f)" % r_auc)
plt.xlabel("False Positive Rate")
plt.ylabel("True Positive Rate")
plt.title("ROC curves: all four models with the new features (v2)")
plt.legend(loc="lower right")
plt.savefig(r"..\outputs\roc_all_models_v2.png", dpi=150, bbox_inches="tight")
plt.show()

# All four models keep the same settings as in version 1, so any change comes from the new features alone. The
# new features improved every model:
#
# | Model | Test AUC v1 | Test AUC v2 |
# |---|---|---|
# | Logistic Regression | 0.900 | **0.916** |
# | Naive Bayes | 0.853 | 0.880 |
# | Random Forest | 0.846 | 0.872 |
# | Decision Tree | 0.624 | 0.661 |
#
# - **Logistic Regression** now catches 36 of the 65 churners (26 before) with only 6 false alarms, and test
# accuracy rises to 91.1%.
# - **Random Forest** catches 28 churners (20 before) with 8 false alarms; its OOB accuracy rises to 87.6%.
# - The **Decision Tree** improves a little, but it still memorises the training rows (train accuracy 1.0) and
# remains the weakest model.
# - A simple model that can be read term by term beats both tree models, so we do not have to give up
# explanation for accuracy.
#
# **Selected model: Logistic Regression with the new features (v2), test AUC 0.916.**

# ## 13. Reading the selected model: significance and odds ratios
#
# The sklearn model gives coefficients on scaled X, which are hard to read in rupees, days or tickets. So we fit
# the same model in statsmodels on the **same training rows**, unscaled, to get p-values and odds ratios we can
# read directly.
#
# For each group of dummies, one group is left out as the **reference**, and the others are compared with it:
# Annual billing, 1-3 tickets (the healthy middle of the expected U-shape), 25+ months of tenure, Organic
# channel, Standard plan and 1-10 employees.
ref=["billing_cycle_Annual","tickets_1-3","tenure_25+","acquisition_channel_Organic","plan_tier_Standard","company_size_1-10"]
cols=[c for c in x3.columns if c not in ref]
lg_full=sm.Logit(ytrain3,sm.add_constant(xtrain3[cols])).fit(disp=0,maxiter=500)
sig_full=pd.DataFrame({"Coefficient":lg_full.params,"Odds ratio":np.exp(lg_full.params),"p-value":lg_full.pvalues})
sig_full["Significance"]=pd.cut(sig_full["p-value"],bins=[0,0.001,0.01,0.05,1],labels=["***","**","*",""],include_lowest=True)
sig_full.sort_values("p-value").round(4)

# 17 terms are significant at p < 0.05. As in Section 5, we keep only these and fit again. When a dummy is
# dropped, its group joins the reference group.
keep=[c for c in sig_full.index if c!="const" and sig_full.loc[c,"p-value"]<0.05]
lg2=sm.Logit(ytrain3,sm.add_constant(xtrain3[keep])).fit(disp=0,maxiter=500)
sig2=pd.DataFrame({"Coefficient":lg2.params,"Odds ratio":np.exp(lg2.params),"p-value":lg2.pvalues})
sig2["Significance"]=pd.cut(sig2["p-value"],bins=[0,0.001,0.01,0.05,1],labels=["***","**","*",""],include_lowest=True)
sig2.sort_values("p-value").round(4)

# Every term stays significant except `seat_utilisation` (p = 0.08): once `usage_trend` and
# `features_used_count` are in, it adds little on its own. We drop it and fit again.
keep.remove("seat_utilisation")
lg3=sm.Logit(ytrain3,sm.add_constant(xtrain3[keep])).fit(disp=0,maxiter=500)
sig3=pd.DataFrame({"Coefficient":lg3.params,"Odds ratio":np.exp(lg3.params),"p-value":lg3.pvalues})
sig3["Significance"]=pd.cut(sig3["p-value"],bins=[0,0.001,0.01,0.05,1],labels=["***","**","*",""],include_lowest=True)
sig3.sort_values("Odds ratio",ascending=False).round(4)
lg3.summary()
lg3.prsquared

# Same final model in sklearn, following the steps of 12.1, using only these terms:
sc4=StandardScaler()
sc4=sc4.fit(xtrain3[keep])
log_reg4=LogisticRegression(max_iter=1000,random_state=42)
log_reg4.fit(sc4.transform(xtrain3[keep]),ytrain3)
lr4_auc=roc_auc_score(ytest3,log_reg4.predict_proba(sc4.transform(xtest3[keep]))[:,1])
lr4_auc

# **16 terms remain, all significant at `*` or better**, with McFadden pseudo R² = 0.38. The reference groups
# are now: annual billing; 1-3 tickets; Organic, CA/Partner Referral and Outbound Sales together; and every
# company size except 11-50. The tenure bands, plan tier, days to renewal and AutoPay dropped out because their
# effect is now carried by the new features (`high_discount_new`, `annual_renewal_90d`, `nps_missing`).
#
# ### Logistic regression equation
#
# Estimated from the training sample:
#
# **log-odds of churn = −4.178 + 2.981 (billing_cycle_Monthly) + 2.190 (annual_renewal_90d) + 1.815 (tickets_4+)
# + 1.474 (high_discount_new) + 1.453 (nps_missing) + 0.965 (tickets_0) + 0.897 (failed_payments_last_90d) +
# 0.867 (Social Ads) + 0.766 (Marketplace) + 0.584 (Paid Search) + 0.526 (price_increase_last_6m) + 0.437
# (unresolved_tickets) + 0.055 (days_since_last_login) − 0.194 (features_used_count) − 0.748
# (company_size_11-50) − 1.426 (usage_trend)**
#
# Probability of churn = 1 / (1 + e^(−log-odds)).
#
# Reading it (each one keeping the other variables the same):
# - A **monthly** customer has about **20 times the odds** of churning of an annual customer whose renewal is
# more than 90 days away. An **annual customer whose renewal falls inside the 90-day window** has about **9
# times** the odds of one whose renewal is further off. Annual contracts protect a customer until the renewal
# comes round.
# - Compared with 1-3 tickets, **4+ tickets** multiplies the odds by 6.1 and **no tickets** by 2.6. The U-shape
# is confirmed.
# - A **25%+ signup discount in the first 6 months** multiplies the odds by 4.4, and **not answering the NPS
# survey** by 4.3.
# - **Each failed payment** multiplies the odds by 2.5.
# - A customer invoicing at **half its earlier rate** (usage_trend 0.5 instead of 1.0) has about **2 times the
# odds** (e^(1.426 × 0.5) = 2.04).
# - **Social Ads** and **Marketplace** customers have about 2.2 to 2.4 times the odds, and **Paid Search** 1.8
# times, compared with Organic, Referral and Outbound customers.
# - Each extra feature used lowers the odds by about 18%. Customers with 11-50 employees have about half the
# odds (0.47) of the others.
#
# **Check on the test rows:** this 16-term model has a test AUC of 0.888, close to the full v2 model (0.916). We
# use it to **read** the drivers, and keep the full v2 model to **score** customers.

# ## 14. Predictor importance (selected model)

# For Logistic Regression, predictor importance is read from the **size of the scaled coefficients**: after
# `StandardScaler` every X is on the same scale, so the sizes can be compared directly. The sign gives the
# direction: positive raises the chance of churn, negative lowers it.
coef3=pd.DataFrame({"Coefficient":log_reg3.coef_[0],"Odds ratio":np.exp(log_reg3.coef_[0])},index=x3.columns)
coef3=coef3.drop("billing_cycle_Annual")  # always the mirror image of billing_cycle_Monthly, so it is shown once #
coef3["Size"]=coef3["Coefficient"].abs()
coef3.sort_values("Size",ascending=False).head(15).round(3)
from matplotlib import pyplot as plt
plt.rcParams.update({"figure.figsize":(7,6)})
plt.rcParams.update({"font.size":12})
top=coef3.sort_values("Size").tail(12)
plt.barh(top.index, top["Coefficient"])
plt.xlabel("Coefficient (scaled X): right raises churn, left lowers it")
plt.title("Top 12 predictors: Logistic Regression (v2)")
plt.savefig(r"..\outputs\predictor_importance.png", dpi=150, bbox_inches="tight")
plt.show()

# Churn rate by group, on all customers, to read the top drivers in plain terms:
grp=pd.concat([ch3["churned_90d"],ch1[["billing_cycle","acquisition_channel","company_size"]],
               ticket_band.rename("tickets"),tenure_band.rename("tenure")],axis=1)
grp["nps"]=np.where(ch3["nps_missing"]==1,"No answer","Answered")
grp["payment"]=np.where(ch3["monthly_no_autopay"]==1,"Monthly, no AutoPay","Other")
for col in ["billing_cycle","nps","payment","tickets","tenure","acquisition_channel","company_size"]:
    print(grp.groupby(col,observed=True)["churned_90d"].agg(["count","mean"]).round(3),"\n")

# **Early-warning list.** Rank the test customers by their predicted chance of churning, and see how many real
# churners are at the top of the list:
risk=pd.DataFrame({"churn_probability":lr3_prob1,"churned":ytest3.values})
risk=risk.sort_values("churn_probability",ascending=False)
lift=[]
for pct in [0.10,0.15,0.20,0.25]:
    n=int(round(len(risk)*pct))
    top_rate=risk.head(n)["churned"].mean()
    caught=risk.head(n)["churned"].sum()/risk["churned"].sum()
    lift.append([f"Top {int(pct*100)}%",n,top_rate,risk["churned"].mean(),top_rate/risk["churned"].mean(),caught])
lift=pd.DataFrame(lift,columns=["Segment","Customers","Churn rate in segment","Overall churn rate","Lift","Share of all churners caught"])
lift.round(3)

# - The top drivers are **NPS non-response, usage trend, billing cycle, an annual renewal inside the window,
# failed payments, the ticket bands, the big-discount flag and days to renewal**, followed by monthly-without-
# AutoPay, features used and price increase.
# - Six of the top nine predictors are new features from Section 12 (`nps_missing`, `usage_trend`,
# `annual_renewal_90d`, the two ticket bands and `high_discount_new`), which is why feature engineering lifted
# AUC.
# - In plain terms (all 1,972 customers): annual 3.1% against monthly 24.6%; no NPS answer 28.3% against 10.4%;
# monthly without AutoPay 31.8% against 10.7%; tickets 22.6% (none), 10.4% (1-3), 39.5% (4+); first 3 months
# 25.6% against 8.9% after 2 years; Social Ads 25.2% against CA/Partner Referral 9.0%.
#
# **Early-warning list.** Ranking the 395 test customers by predicted churn probability:
# - the **top 15%** (59 customers) churn at **72.9%, 4.4 times the average** of 16.5%, and hold **66% of all
# churners**;
# - the **top 20%** (79 customers) churn at 60.8%, 3.7 times the average, and hold 74% of all churners.
#
# Across the whole base of about 2,000 customers, the top 15% is about 300 accounts a quarter, a list the
# customer success team can work through by hand.

# ## 15. Business strategies

# The recommendations follow the order of the predictors in the selected model.
#
# 1. **Start an early-warning list (all drivers together).** Score every active customer each month with the
# model and hand the top 15% to customer success. On the test rows this list churns at 73% and contains two
# thirds of all churners. Today the team only acts when a customer asks to cancel.
#
# 2. **Treat silence as a warning sign (nps_missing, ticket bands).** Customers who skip the NPS survey churn at
# 28% against 10% (about 4.3 times the odds), and customers who raise no tickets churn at 23% against 10% for
# those with 1-3. The quiet customer is often the one drifting away. Both groups should get a check-in call
# instead of being read as "no news is good news". At the other end, accounts with 4 or more tickets (40% churn)
# should have their open tickets escalated.
#
# 3. **Move monthly customers to annual plans, and prepare early for renewals (billing_cycle,
# annual_renewal_90d).** Annual customers churn at 3%, monthly customers at 25%. Offer an annual plan, with a
# small discount if needed, to monthly customers who have been active for a few months and are using the product
# well. For annual customers, start the renewal conversation 90 days before the date, since the renewal window
# multiplies their odds by about 9.
#
# 4. **Run an adoption programme (usage_trend, features_used_count).** A customer whose invoicing halves has
# about twice the odds of churning. Trigger a call when a customer's 30-day invoices fall well below its own
# earlier average, and help customers use more features (each extra feature used lowers the odds by about 18%).
#
# 5. **Fix payment friction (failed_payments_last_90d, monthly_no_autopay).** Each failed payment multiplies the
# odds by about 2.5, and monthly customers without AutoPay churn at 32%. Push AutoPay at signup and at renewal,
# and retry failed payments with reminders before the account lapses.
#
# 6. **Use discounts with discipline (high_discount_new, price_increase_last_6m).** Customers won with a
# discount of 25% or more churn at about a third in their first 6 months (4.4 times the odds). Limit deep signup
# discounts, or tie them to finishing onboarding. When prices go up, explain the increase in advance, especially
# to small and Basic-plan customers.
#
# 7. **Judge channels by how long their customers stay (acquisition_channel).** Social Ads (25%) and Paid Search
# (21%) customers churn far more than CA/Partner Referral customers (9%), and this holds even after the other
# drivers are taken into account. Compare each channel's cost of winning a customer with how long its customers
# stay, and move budget towards partner referral where the costs are similar.

# Borrower value prediction: 12-month net revenue of each personal-loan borrower, predicted at the end of month 3.
# Cleaning, correlation and ANOVA checks, linear regression with variable selection, regression tree, random forest,
# gradient boosting, the loan_at_risk feature, and predictor importance.
# Exported from a Jupyter notebook; run the cells in order. Data file: data/raw/borrower_value_raw.csv


# # Predicting Borrower Value using Linear Regression

# ## 1. Business Problem
#
# A digital lender gives unsecured personal loans of ₹20,000 to ₹5,00,000 for 6 to 36 months through its mobile
# app. Borrowers come in through five channels: Organic, Referral, Paid Digital, Partner Platform and DSA. Today
# the lender approves and prices loans only on default risk. It does not know how much money each borrower
# actually makes for the company after adding interest, fees and cross-sell income and subtracting credit
# losses. Because of this, it cannot decide which channels deserve more marketing spend, which credit cutoffs
# are losing money, or which borrowers to focus on for retention and collections.

# ## 2. Objective
#
# To predict the **12-month net revenue of each borrower** at the end of the 3rd month of the loan, find the
# factors that drive it, and convert them into business strategies.
#
# **Dependent variable (Y):** `net_revenue_12m` (₹) = interest + processing fee + penalty/bounce charges +
# foreclosure charges + cross-sell commission − credit loss, over the first 12 months. It is negative when a
# borrower defaults early.
#
# Only information available by month 3 (onboarding details and first 90 days of behaviour) is used as X.
#
# ### Independent variables (X) and expected effect on Y
#
# | Variable | Meaning | Expected effect on Y | Reason |
# |---|---|---|---|
# | age | Age in years | + (small) | more settled borrowers repay better |
# | city_tier | Tier 1 / 2 / 3 city | Tier 1 higher | higher incomes, easier recovery |
# | employment_type | Salaried / Self-employed / Gig | Salaried higher | steady, verifiable income |
# | years_at_current_job | Years in current job | + | job stability |
# | monthly_income | Verified monthly income (₹) | + | can repay larger loans |
# | annual_income_declared | Income declared on the form (₹) | + | same as above, but self-reported |
# | bureau_score | Credit score (300 to 900) | + | lower chance of default |
# | existing_loans_count | Loans with other lenders | − | already carrying debt |
# | credit_enquiries_6m | Loan enquiries in last 6 months | − | credit hungry |
# | acquisition_channel | Organic / Referral / Paid Digital / Partner Platform / DSA | Organic, Referral higher
# | borrowers who come on their own are usually better |
# | is_repeat_borrower | 1 if borrowed before | + | already repaid once |
# | device_type | Android / iOS | + for iOS (small) | rough proxy for income |
# | loan_amount | Loan amount (₹) | + | more interest and fees |
# | tenure_months | Loan tenure | + | more months of interest |
# | interest_rate_pa | Interest rate (%) | + | more interest per rupee |
# | processing_fee_pct | Processing fee (% of loan) | + | fee income |
# | emi_to_income | Total EMIs / monthly income | − | stretched borrower |
# | autopay_enabled | 1 if autopay set up | + | fewer missed EMIs |
# | app_sessions_first_30d | App sessions in first 30 days | + | engaged customer |
# | dpd_first_90d | Max days past due in first 90 days | − (strong) | early sign of default |
# | bounced_emis_first_90d | EMI bounces in first 90 days | − (strong) | early sign of default |
# | cross_sell_products | Extra products bought | + | commission income |
#
# `borrower_id` and `application_date` are identifiers and are not used as X.
import pandas as pd
import numpy as np

# ## 3. Importing the data
bv=pd.read_csv(r"data/raw/borrower_value_raw.csv")
bv.shape
bv.head()
bv.info()

# ## 4. Data Cleaning

# ### 4.1 Missing values
bv.isna().sum()

# ### 4.2 Duplicate rows
bv.duplicated().sum()
bv=bv.drop_duplicates()  # removing exact duplicate rows #
bv.shape

# ### 4.3 Rows with no Y value
bv=bv.dropna(subset=["net_revenue_12m"])  # a row without Y cannot be used to train or test the model #
bv.shape

# ### 4.4 monthly_income is stored as text
#
# Some values have `Rs`, `₹` or commas, so Python reads the whole column as text.
bv.loc[bv["monthly_income"].str.contains(",", na=False), "monthly_income"].head()
bv["monthly_income"]=bv["monthly_income"].str.replace("Rs","").str.replace("₹","").str.replace(",","").str.strip()
bv["monthly_income"]=bv["monthly_income"].astype(float)
bv["monthly_income"].describe()

# ### 4.5 Same category written in different ways
bv["city_tier"].value_counts()
bv["city_tier"]=bv["city_tier"].str.strip().str.lower()  # remove extra spaces and make everything lower case #
d1={"tier 1":"Tier 1","tier1":"Tier 1","t1":"Tier 1","tier-1":"Tier 1",
    "tier 2":"Tier 2","tier2":"Tier 2","t2":"Tier 2","tier-2":"Tier 2",
    "tier 3":"Tier 3","tier3":"Tier 3","t3":"Tier 3","tier-3":"Tier 3"}
bv["city_tier"]=bv["city_tier"].map(d1)
bv["city_tier"].value_counts()
bv["employment_type"].value_counts()
bv["employment_type"]=bv["employment_type"].str.strip().str.lower()
d2={"salaried":"Salaried","self-employed":"Self-employed","self employed":"Self-employed",
    "selfemployed":"Self-employed","gig":"Gig","gig worker":"Gig"}
bv["employment_type"]=bv["employment_type"].map(d2)
bv["employment_type"].value_counts()
bv["acquisition_channel"].value_counts()
bv["acquisition_channel"]=bv["acquisition_channel"].str.strip().str.lower()
d3={"organic":"Organic","referral":"Referral","referal":"Referral",
    "paid digital":"Paid Digital","paid_digital":"Paid Digital",
    "partner platform":"Partner Platform","partner":"Partner Platform",
    "dsa":"DSA","d.s.a":"DSA"}
bv["acquisition_channel"]=bv["acquisition_channel"].map(d3)
bv["acquisition_channel"].value_counts()
bv["autopay_enabled"].value_counts()
bv["autopay_enabled"]=bv["autopay_enabled"].str.strip().str.lower()
d4={"yes":1,"y":1,"1":1,"no":0,"n":0,"0":0}
bv["autopay_enabled"]=bv["autopay_enabled"].map(d4)
bv["autopay_enabled"].value_counts()

# ### 4.6 Impossible values
bv[["age","bureau_score","tenure_months","interest_rate_pa"]].describe()

# - `age` has values like 0 and 199, so anything outside 18 to 75 is treated as missing
# - `bureau_score` must be between 300 and 900, values like 0, 1 and 999 are treated as missing
# - `tenure_months` has a few negative values (-6, -18), which is just a sign error
# - `interest_rate_pa` has a few values like 0.13, which means 13% was typed as a fraction
bv.loc[(bv["age"]<18)|(bv["age"]>75),"age"]=np.nan
bv.loc[(bv["bureau_score"]<300)|(bv["bureau_score"]>900),"bureau_score"]=np.nan
bv["tenure_months"]=bv["tenure_months"].abs()
bv.loc[bv["interest_rate_pa"]<1,"interest_rate_pa"]=bv["interest_rate_pa"]*100
bv[["age","bureau_score","tenure_months","interest_rate_pa"]].describe()

# ### 4.7 Filling missing values
#
# Numeric columns are filled with the median (income and score are skewed, so median is safer than mean).
# Categorical columns are filled with the most common value (mode).
bv["monthly_income"]=bv["monthly_income"].fillna(bv["monthly_income"].median())
bv["years_at_current_job"]=bv["years_at_current_job"].fillna(bv["years_at_current_job"].median())
bv["age"]=bv["age"].fillna(bv["age"].median())
bv["bureau_score"]=bv["bureau_score"].fillna(bv["bureau_score"].median())
bv["app_sessions_first_30d"]=bv["app_sessions_first_30d"].fillna(bv["app_sessions_first_30d"].median())
bv["city_tier"]=bv["city_tier"].fillna(bv["city_tier"].mode()[0])
bv["acquisition_channel"]=bv["acquisition_channel"].fillna(bv["acquisition_channel"].mode()[0])
bv.isna().sum()

# ### 4.8 Dropping columns that are not predictors
bv=bv.drop(["borrower_id","application_date"],axis=1)
bv.shape
bv.info()

# After cleaning: 1,970 borrowers (from 2,000), no missing values, all categories consistent.

# ## 5. Checking each X against Y

# All checks in this section use only the **training rows (70%)**. The test rows (30%) are kept aside until the
# final MAE, so they have no say in which variables we pick. The same `test_size` and `random_state` are used
# later, so the model in Section 6 trains on exactly these rows.
from sklearn.model_selection import train_test_split
bv_train,bv_test=train_test_split(bv,test_size=0.3,random_state=42)
bv_train.shape
bv_test.shape

# ### 5.1 Correlation of numeric X with Y
tr_num=bv_train.drop(["city_tier","employment_type","acquisition_channel","device_type"],axis=1)
tr_num.corr()["net_revenue_12m"].sort_values()

# `dpd_first_90d` (-0.61) and `bounced_emis_first_90d` (-0.49) have the strongest link with Y, as expected.
# `loan_amount` (+0.36) is the strongest positive one. `age` and `processing_fee_pct` (0.05) are very weak on
# their own.

# ### 5.2 One-way ANOVA for categorical X
import statsmodels.api as sm
from statsmodels.formula.api import ols
model=ols("net_revenue_12m ~ C(city_tier)",data=bv_train).fit()
sm.stats.anova_lm(model)
model=ols("net_revenue_12m ~ C(employment_type)",data=bv_train).fit()
sm.stats.anova_lm(model)
model=ols("net_revenue_12m ~ C(acquisition_channel)",data=bv_train).fit()
sm.stats.anova_lm(model)
model=ols("net_revenue_12m ~ C(device_type)",data=bv_train).fit()
sm.stats.anova_lm(model)

# On their own, `city_tier` and `employment_type` have p < 0.05, and `acquisition_channel` just makes it (p =
# 0.048), so average Y differs across their groups. `device_type` (p = 0.66) makes no difference.

# ### 5.3 Full regression with all X (statistical model)
reg_ols=ols("net_revenue_12m ~ C(city_tier)+C(employment_type)+C(acquisition_channel)+C(device_type)+age+years_at_current_job+monthly_income+annual_income_declared+bureau_score+existing_loans_count+credit_enquiries_6m+is_repeat_borrower+loan_amount+tenure_months+interest_rate_pa+processing_fee_pct+emi_to_income+autopay_enabled+app_sessions_first_30d+dpd_first_90d+bounced_emis_first_90d+cross_sell_products",data=bv_train).fit()
reg_ols.summary()

# ### Significance stars
#
# statsmodels shows p-values but not stars, so we add them: `***` p < 0.001, `**` p < 0.01, `*` p < 0.05, blank
# = not significant.
sig=pd.DataFrame({"Coefficient":reg_ols.params,"p-value":reg_ols.pvalues})
sig["Significance"]=pd.cut(sig["p-value"],bins=[0,0.001,0.01,0.05,1],labels=["***","**","*",""],include_lowest=True)
sig

# Adjusted R² = 0.522. Variables with **p < 0.05** (tried as a smaller model in Section 7.1):
#
# `years_at_current_job`, `bureau_score`, `credit_enquiries_6m`, `loan_amount`, `tenure_months`,
# `interest_rate_pa`, `processing_fee_pct`, `emi_to_income`, `app_sessions_first_30d`, `dpd_first_90d`,
# `cross_sell_products`
#
# Points compared with the hypothesis table:
# - `dpd_first_90d` is strongly negative, as expected.
# - `emi_to_income` and `credit_enquiries_6m` are negative, as expected (stretched or credit-hungry borrowers
# are worth less).
# - `interest_rate_pa` and `processing_fee_pct` are positive once risk is accounted for, as expected. (Their
# simple correlation was negative because risky borrowers get charged more.)
# - `city_tier`, `employment_type` and `acquisition_channel` were significant on their own in ANOVA, but not
# once loan size and risk are in the model. So their effect comes through the kind of loans and borrowers they
# bring, not the label itself.
# - `bounced_emis_first_90d` drops out because it moves together with `dpd_first_90d` (a borrower who bounces
# EMIs is also late).
# - `autopay_enabled`, `is_repeat_borrower`, `existing_loans_count`, both income variables and `age` are not
# significant, which goes against our expectation.

# ## 6. Linear Regression (all variables)
bv_cat=bv.select_dtypes(object)
bv_num=bv.select_dtypes(["int","float"])  # our numeric columns are both int and float #
bv_num.head()
bv_cat.head()
dummies=pd.get_dummies(bv_cat)
dummies
bv1=pd.concat([dummies,bv_num],axis=1)
bv1.head()
bv1.shape

# 31 X columns (13 dummies + 18 numeric) and Y as the last column.
x=bv1.iloc[:,0:31]
x
y=bv1.iloc[:,31:32]
y
import sklearn
from sklearn import set_config
set_config(display="text")  # show fitted models as plain text, so the output looks the same on any computer #
from sklearn.model_selection import train_test_split
xtrain,xtest,ytrain,ytest=train_test_split(x,y,test_size=0.3,random_state=42)
xtrain.shape
ytrain.shape
xtest.shape
ytest.shape
(xtrain.index.sort_values()==bv_train.index.sort_values()).all()  # True = same training rows as in Section 5 #
from sklearn import linear_model
from sklearn.linear_model import LinearRegression
reg=linear_model.LinearRegression()
reg.fit(xtrain,ytrain)
ypred=reg.predict(xtest)
ypred
import sklearn.metrics as metrics
print("Coefficients:",reg.coef_)
print("Intercept:",reg.intercept_)
r2=metrics.r2_score(ytest,ypred)
r2
mae=metrics.mean_absolute_error(ytest,ypred)
mse=metrics.mean_squared_error(ytest,ypred)
mae
mse

# ### MAE base
m=np.mean(ytest)
d=ytest-m
mae_base=np.mean(abs(d))
mse_base=np.mean(d**2)
mae_base
mse_base
reg.predict(xtest.iloc[[0]])  # an example to estimate y for one borrower #

# The course example types the X values by hand. With 31 X columns that is not practical, so we use the first
# test borrower's row instead. We also use `random_state=42` (our project's standard) instead of 24; the method
# is the same.

# ### Cross validation (5-fold, on the training data)
#
# A single train/test split can be lucky or unlucky. In 5-fold cross validation the training data is cut into 5
# equal parts. The model is trained on 4 parts and tested on the 5th, and this is repeated 5 times so each part
# is the test once. The average of the 5 MAEs is a more reliable score.
#
# We use this CV MAE to **compare and choose** between models. The test set is only used at the end to confirm
# the choice.
from sklearn.model_selection import cross_val_score
cv_mae=-cross_val_score(linear_model.LinearRegression(),xtrain,ytrain,cv=5,scoring="neg_mean_absolute_error")  # sklearn gives MAE as a negative number, so we put a minus sign in front #
cv_mae
cv_mae.mean()

# ## 7. Improving Linear Regression

# ### 7.1 Only the significant variables
#
# Keep only the 11 variables with p < 0.05 in the full regression (Section 5.3). All of them are numeric, so no
# dummies are needed.
bv2=bv[["years_at_current_job","bureau_score","credit_enquiries_6m","loan_amount","tenure_months","interest_rate_pa",
         "processing_fee_pct","emi_to_income","app_sessions_first_30d","dpd_first_90d","cross_sell_products","net_revenue_12m"]]
bv2.shape
x2=bv2.iloc[:,0:11]
x2
y2=bv2.iloc[:,11:12]
y2
xtrain2,xtest2,ytrain2,ytest2=train_test_split(x2,y2,test_size=0.3,random_state=42)  # same random_state, so same rows as before #
xtrain2.shape
ytrain2.shape
xtest2.shape
ytest2.shape
reg2=linear_model.LinearRegression()
reg2.fit(xtrain2,ytrain2)
ypred2=reg2.predict(xtest2)
ypred2
print("Coefficients:",reg2.coef_)
print("Intercept:",reg2.intercept_)
r2_2=metrics.r2_score(ytest2,ypred2)
r2_2
mae2=metrics.mean_absolute_error(ytest2,ypred2)
mse2=metrics.mean_squared_error(ytest2,ypred2)
mae2
mse2

# MAE base stays the same (about ₹15,990) because the test rows are the same.
cv_mae2=-cross_val_score(linear_model.LinearRegression(),xtrain2,ytrain2,cv=5,scoring="neg_mean_absolute_error")
cv_mae2
cv_mae2.mean()

# ### 7.2 Feature engineering
#
# Two new variables, made only from X (Y is never used):
#
# - **loan_at_risk** = `loan_amount` if the borrower is more than 30 days late in the first 90 days, otherwise
# 0. 30+ days past due is the usual early-default warning in lending. When a big loan goes bad, the loss is much
# bigger than when a small one does, and a straight line on `loan_amount` and `dpd_first_90d` separately cannot
# show this.
# - **fee_amount** = `loan_amount` × `processing_fee_pct` / 100, the actual ₹ fee earned.
#
# They are inserted at the front so Y stays the last column.
bv3=bv2.copy()
bv3.insert(0,"loan_at_risk",bv3["loan_amount"]*(bv3["dpd_first_90d"]>30))
bv3.insert(1,"fee_amount",bv3["loan_amount"]*bv3["processing_fee_pct"]/100)
bv3.head()
bv3.shape
x3=bv3.iloc[:,0:13]
x3
y3=bv3.iloc[:,13:14]
y3
xtrain3,xtest3,ytrain3,ytest3=train_test_split(x3,y3,test_size=0.3,random_state=42)  # same random_state, so same rows as before #
xtrain3.shape
ytrain3.shape
xtest3.shape
ytest3.shape
reg3=linear_model.LinearRegression()
reg3.fit(xtrain3,ytrain3)
ypred3=reg3.predict(xtest3)
ypred3
print("Coefficients:",reg3.coef_)
print("Intercept:",reg3.intercept_)
r2_3=metrics.r2_score(ytest3,ypred3)
r2_3
mae3=metrics.mean_absolute_error(ytest3,ypred3)
mse3=metrics.mean_squared_error(ytest3,ypred3)
mae3
mse3

# MAE base stays the same (about ₹15,990) because the test rows are the same.
cv_mae3=-cross_val_score(linear_model.LinearRegression(),xtrain3,ytrain3,cv=5,scoring="neg_mean_absolute_error")
cv_mae3
cv_mae3.mean()

# ### 7.3 Final model: significance check and regression equation
#
# Before writing the equation, check that every term in the 7.2 model is still significant. We fit the same
# model with `ols` on the same training rows.
tr3=bv3.loc[xtrain3.index]  # training rows of bv3 #
reg_ols3=ols("net_revenue_12m ~ loan_at_risk+fee_amount+years_at_current_job+bureau_score+credit_enquiries_6m+loan_amount+tenure_months+interest_rate_pa+processing_fee_pct+emi_to_income+app_sessions_first_30d+dpd_first_90d+cross_sell_products",data=tr3).fit()
reg_ols3.summary()
sig3=pd.DataFrame({"Coefficient":reg_ols3.params,"p-value":reg_ols3.pvalues})
sig3["Significance"]=pd.cut(sig3["p-value"],bins=[0,0.001,0.01,0.05,1],labels=["***","**","*",""],include_lowest=True)
sig3

# `fee_amount`, `processing_fee_pct` and `credit_enquiries_6m` are no longer significant. `fee_amount` and
# `processing_fee_pct` carry the same information, and the effect of `credit_enquiries_6m` is now picked up by
# `loan_at_risk` and `emi_to_income`. Drop these three and fit again.
reg_ols4=ols("net_revenue_12m ~ loan_at_risk+years_at_current_job+bureau_score+loan_amount+tenure_months+interest_rate_pa+emi_to_income+app_sessions_first_30d+dpd_first_90d+cross_sell_products",data=tr3).fit()
reg_ols4.summary()
sig4=pd.DataFrame({"Coefficient":reg_ols4.params,"p-value":reg_ols4.pvalues})
sig4["Significance"]=pd.cut(sig4["p-value"],bins=[0,0.001,0.01,0.05,1],labels=["***","**","*",""],include_lowest=True)
sig4

# All terms are now significant (`**` or `***`). Adjusted R² = 0.591.
#
# ### Regression equation
#
# Estimated from the training sample, this is our estimate of the population equation:
#
# **Net revenue (₹) = −69,733 − 0.414 × loan_at_risk + 0.125 × loan_amount − 646.9 × dpd_first_90d + 64.3 ×
# bureau_score − 13,188 × emi_to_income + 783.3 × interest_rate_pa + 470.1 × app_sessions_first_30d + 2,249 ×
# cross_sell_products + 165.7 × tenure_months + 592.8 × years_at_current_job**
#
# Reading it (each one keeping the other variables the same):
# - Each extra day past due in the first 90 days lowers net revenue by about ₹647.
# - Each extra ₹1 lakh of loan adds about ₹12,500 if the borrower stays under 30 days late. If the borrower goes
# 30+ days late, the same ₹1 lakh changes net revenue by 0.125 − 0.414 = −0.289 per rupee, a loss of about
# ₹28,900.
# - Each 10 extra bureau score points adds about ₹643.
# - Each extra cross-sell product adds about ₹2,249.
# - An EMI-to-income ratio 0.1 higher lowers net revenue by about ₹1,319.

# Same final model in sklearn, following the same steps as Section 6:
bv4=bv3.drop(["fee_amount","credit_enquiries_6m","processing_fee_pct"],axis=1)
bv4.shape
x4=bv4.iloc[:,0:10]
x4
y4=bv4.iloc[:,10:11]
y4
xtrain4,xtest4,ytrain4,ytest4=train_test_split(x4,y4,test_size=0.3,random_state=42)  # same random_state, so same rows as before #
xtrain4.shape
ytrain4.shape
xtest4.shape
ytest4.shape
reg4=linear_model.LinearRegression()
reg4.fit(xtrain4,ytrain4)
ypred4=reg4.predict(xtest4)
ypred4
print("Coefficients:",reg4.coef_)
print("Intercept:",reg4.intercept_)
r2_4=metrics.r2_score(ytest4,ypred4)
r2_4
mae4=metrics.mean_absolute_error(ytest4,ypred4)
mse4=metrics.mean_squared_error(ytest4,ypred4)
mae4
mse4

# MAE base stays the same (about ₹15,990) because the test rows are the same.
cv_mae4=-cross_val_score(linear_model.LinearRegression(),xtrain4,ytrain4,cv=5,scoring="neg_mean_absolute_error")
cv_mae4
cv_mae4.mean()

# ### Comparing the Linear Regression models
result_lr=pd.DataFrame({"Model":["MAE base","Linear Regression (all variables)","Linear Regression (significant variables)","Linear Regression (significant + new features)","Linear Regression final (only significant terms)"],
                     "CV MAE (train)":[np.nan,cv_mae.mean(),cv_mae2.mean(),cv_mae3.mean(),cv_mae4.mean()],
                     "Test MAE":[mae_base,mae,mae2,mae3,mae4],
                     "R2":[np.nan,r2,r2_2,r2_3,r2_4]})
result_lr["% better than base"]=(mae_base-result_lr["Test MAE"])/mae_base*100
result_lr

# The significant + new features model has the lowest CV MAE (about ₹9,650). The final model is only ₹27 (0.3%)
# higher, with 3 fewer variables and every term significant, so it is kept as the **best Linear Regression
# model** (test MAE about ₹9,330, R² 0.60).
#
# Next, the tree models are run on the **same x, y and the same train/test split** as Section 6 (all 31
# variables), using the course settings.

# ## 8. Regression Tree
#
# Same steps and settings as the course's Regression Tree template. We add `random_state=42` to the model so the
# result is the same every time the notebook runs; nothing else changes.
from sklearn import tree
from sklearn.tree import DecisionTreeRegressor
dt=DecisionTreeRegressor(random_state=42)
dt=dt.fit(xtrain,ytrain)
ypred_dt=dt.predict(xtest)
ypred_dt

# The full tree has hundreds of branches, so we print only the top 3 levels to read the first splits.
text_form=tree.export_text(dt,feature_names=list(x.columns),max_depth=3)
print(text_form)
x.columns
features_dt=pd.DataFrame(dt.feature_importances_,index=x.columns)
features_dt
mae_dt=metrics.mean_absolute_error(ytest,ypred_dt)
mse_dt=metrics.mean_squared_error(ytest,ypred_dt)
mae_dt
mse_dt
m=np.mean(ytest)
d=ytest-m
mae_base=np.mean(abs(d))
mse_base=np.mean(d**2)
mae_base
mse_base

# Cross validation (5-fold, training data), same as for Linear Regression:
cv_dt=-cross_val_score(DecisionTreeRegressor(random_state=42),xtrain,ytrain,cv=5,scoring="neg_mean_absolute_error")
cv_dt
cv_dt.mean()

# The tree beats Linear Regression on the test set, but its CV MAE is higher and varies more. A single fully
# grown tree tends to memorise the training data.

# ## 9. Random Forest
#
# Same steps and settings as the course's Random Forest template (`max_features=6`, `n_estimators=120`,
# `oob_score=True`), plus `random_state=42`.
#
# **OOB (out-of-bag) MAE:** each tree is trained on a random sample of the training rows. The rows a tree did
# not see are used to test it, which gives a built-in validation score without touching the test set.
from sklearn.ensemble import RandomForestRegressor
rf=RandomForestRegressor(max_features=6,n_estimators=120,oob_score=True,random_state=42)
rf=rf.fit(xtrain,ytrain)
rf.oob_prediction_
oob_mae=metrics.mean_absolute_error(ytrain,rf.oob_prediction_)
print("OOB MAE:",oob_mae)
ypred_rf=rf.predict(xtest)
mae_rf=metrics.mean_absolute_error(ytest,ypred_rf)
mse_rf=metrics.mean_squared_error(ytest,ypred_rf)
mae_rf
mse_rf
m=np.mean(ytest)
d=ytest-m
mae_base=np.mean(abs(d))
mse_base=np.mean(d**2)
mae_base
mse_base
x.columns
features_rf=pd.DataFrame(rf.feature_importances_,index=x.columns)
features_rf
from matplotlib import pyplot as plt
plt.rcParams.update({"figure.figsize":(6,6)})
plt.rcParams.update({"font.size":12})
feature_names=x.columns # lists out the column names for the x #
plt.barh(feature_names, rf.feature_importances_)

# Cross validation (5-fold, training data):
cv_rf=-cross_val_score(RandomForestRegressor(max_features=6,n_estimators=120,random_state=42),xtrain,ytrain.values.ravel(),cv=5,scoring="neg_mean_absolute_error")  # .values.ravel() turns y into a single list and avoids a warning #
cv_rf
cv_rf.mean()

# ## 10. Gradient Boosting
#
# Same steps and settings as the course's Gradient Boost template (`max_depth=3`, `n_estimators=120`,
# `learning_rate=0.10`), plus `random_state=42`.
from sklearn.ensemble import GradientBoostingRegressor
gb=GradientBoostingRegressor(max_depth=3,n_estimators=120,learning_rate=0.10,random_state=42)
gb=gb.fit(xtrain,ytrain)
y_pred_gb=gb.predict(xtest)
mae_gb=metrics.mean_absolute_error(ytest,y_pred_gb)
mse_gb=metrics.mean_squared_error(ytest,y_pred_gb)
mae_gb
mse_gb
m=np.mean(ytest)
d=ytest-m
mae_base=np.mean(abs(d))
mse_base=np.mean(d**2)
mae_base
mse_base
x.columns
features_gb=pd.DataFrame(gb.feature_importances_,index=x.columns)
features_gb
plt.barh(feature_names, gb.feature_importances_)

# Cross validation (5-fold, training data):
cv_gb=-cross_val_score(GradientBoostingRegressor(max_depth=3,n_estimators=120,learning_rate=0.10,random_state=42),xtrain,ytrain.values.ravel(),cv=5,scoring="neg_mean_absolute_error")
cv_gb
cv_gb.mean()

# ## 11. Comparing all the models
#
# All models use the same test rows, so they share the same MAE base.
result=pd.DataFrame({"Model":["MAE base","Linear Regression (all variables)","Linear Regression (final)","Regression Tree","Random Forest","Gradient Boosting"],
                     "CV MAE (train)":[np.nan,cv_mae.mean(),cv_mae4.mean(),cv_dt.mean(),cv_rf.mean(),cv_gb.mean()],
                     "Test MAE":[mae_base,mae,mae4,mae_dt,mae_rf,mae_gb],
                     "R2":[np.nan,r2,r2_4,metrics.r2_score(ytest,ypred_dt),metrics.r2_score(ytest,ypred_rf),metrics.r2_score(ytest,y_pred_gb)]})
result["% better than base"]=(mae_base-result["Test MAE"])/mae_base*100
result

# - Every model beats the MAE base (about ₹15,990).
# - All three tree models beat the final Linear Regression on test MAE. A straight line cannot capture effects
# like a borrower turning bad, where losses jump sharply; trees can.
# - The Regression Tree has a lower test MAE than Linear Regression (about ₹9,090) but a higher CV MAE (about
# ₹9,920). A single fully grown tree memorises the training data, so its result is not stable.
# - **Gradient Boosting has the lowest CV MAE (about ₹7,420) and the lowest test MAE (about ₹7,530), about 53%
# better than base.** Random Forest is next (test MAE about ₹7,960). Random Forest's R² is slightly higher, but
# the project chooses on MAE.
#
# **Best model: Gradient Boosting.**

# ## 12. Feature engineering for Gradient Boosting
#
# Add the `loan_at_risk` variable from Section 7.2 (loan amount if the borrower is more than 30 days late,
# otherwise 0) to the full set of variables, and run Gradient Boosting again with the same settings and the same
# split. It is inserted at the front so Y stays the last column.
bv5=bv1.copy()
bv5.insert(0,"loan_at_risk",bv5["loan_amount"]*(bv5["dpd_first_90d"]>30))
bv5.head()
bv5.shape
x5=bv5.iloc[:,0:32]
x5
y5=bv5.iloc[:,32:33]
y5
xtrain5,xtest5,ytrain5,ytest5=train_test_split(x5,y5,test_size=0.3,random_state=42)  # same random_state, so same rows as before #
xtrain5.shape
ytrain5.shape
xtest5.shape
ytest5.shape
gb2=GradientBoostingRegressor(max_depth=3,n_estimators=120,learning_rate=0.10,random_state=42)
gb2=gb2.fit(xtrain5,ytrain5)
y_pred_gb2=gb2.predict(xtest5)
mae_gb2=metrics.mean_absolute_error(ytest5,y_pred_gb2)
mse_gb2=metrics.mean_squared_error(ytest5,y_pred_gb2)
mae_gb2
mse_gb2

# MAE base stays the same (about ₹15,990) because the test rows are the same.
cv_gb2=-cross_val_score(GradientBoostingRegressor(max_depth=3,n_estimators=120,learning_rate=0.10,random_state=42),xtrain5,ytrain5.values.ravel(),cv=5,scoring="neg_mean_absolute_error")
cv_gb2
cv_gb2.mean()
result.loc[len(result)]=["Gradient Boosting + loan_at_risk",cv_gb2.mean(),mae_gb2,metrics.r2_score(ytest5,y_pred_gb2),(mae_base-mae_gb2)/mae_base*100]
result

# Adding `loan_at_risk` lowers the CV MAE from about ₹7,420 to ₹7,320 and the test MAE from about ₹7,530 to
# ₹7,340 (about 54% better than base), and R² rises to 0.70. The gain is smaller than it was for Linear
# Regression, because the trees already pick up part of this effect on their own, but it shows on both CV and
# test.
#
# **Selected model: Gradient Boosting + loan_at_risk.**

# ## 13. Predictor importance (selected model: Gradient Boosting + loan_at_risk)
x5.columns
features=pd.DataFrame(gb2.feature_importances_,index=x5.columns,columns=["Importance"])
features.sort_values("Importance",ascending=False)
feature_names=x5.columns
plt.barh(feature_names, gb2.feature_importances_)

# A few group averages to read the top drivers in ₹ terms:
bv5.groupby(bv5["dpd_first_90d"]>30)["net_revenue_12m"].agg(["count","mean"])
bv.groupby("employment_type")["net_revenue_12m"].agg(["count","mean"])
bv.groupby("acquisition_channel")["net_revenue_12m"].agg(["count","mean"])

# - `dpd_first_90d` (about 49%) and `loan_amount` (about 28%) together make up more than three quarters of the
# model's importance.
# - Next come `interest_rate_pa`, `loan_at_risk`, `emi_to_income`, the self-employed flag and `bureau_score`.
# - `acquisition_channel`, `city_tier`, `device_type` and `autopay_enabled` are close to zero.
# - This matches the regression: the same variables come out on top, which gives confidence in the business
# conclusions below.

# ## 14. Business strategies
#
# 1. **Collections (dpd_first_90d, about half of the model's importance).** Days past due in the first 90 days
# is by far the strongest driver. Only about 3% of borrowers cross 30 days late, but they lose about ₹70,700
# each while everyone else earns about ₹17,600. Start collection calls before a borrower reaches 30 days late,
# and call the largest loans first, since they carry the biggest loss.
#
# 2. **Loan size (loan_amount, second biggest driver).** Bigger loans earn more as long as they are repaid.
# Offer higher limits and top-ups to borrowers with good bureau scores and clean first-90-day repayment, and
# keep first loans smaller for riskier profiles.
#
# 3. **Pricing (interest_rate_pa).** Interest rate is the next most important driver and, from the regression,
# adds value once risk is accounted for. Keep risk-based pricing rather than cutting rates to win volume.
#
# 4. **Credit policy (emi_to_income, bureau_score).** Borrowers whose EMIs already take a large share of income
# are worth less, and higher bureau scores are worth more. Set a maximum EMI-to-income limit at approval, and
# give low-score applicants a smaller loan instead of rejecting outright.
#
# 5. **Gig workers (employment_type).** Gig borrowers average about ₹2,500 net revenue against about ₹16,700 for
# salaried borrowers. Use lower starting limits for gig workers and raise them after clean repayment.
#
# 6. **Channels (acquisition_channel).** Referral (about ₹18,900) and Partner Platform (about ₹16,300) borrowers
# are worth more on average than DSA and Paid Digital (about ₹12,000 each), but channel itself has very low
# importance in the model and is not significant in the regression. The gap comes from the kind of borrowers
# each channel brings. Judge channels on the quality and loan size of their borrowers against their acquisition
# cost, and shift budget towards Referral where its cost per borrower is similar.

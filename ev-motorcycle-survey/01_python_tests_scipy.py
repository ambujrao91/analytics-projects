# EV motorcycle survey: the hypothesis tests in Python (scipy), used to cross-check the
# Excel workbook: one- and two-sample t-tests, chi-square, ANOVA, correlation and regression.
# Input: EV_TwoWheelerResearch_.xlsx (sheet 'User Responses', n = 25)

import pandas as pd, numpy as np
from scipy import stats

df = pd.read_excel('EV_TwoWheelerResearch_.xlsx', sheet_name='User Responses')
n = len(df)
print("n =", n)

scale_map = {'Strongly Disagree':1,'Disagree':2,'Neutral':3,'Agree':4,'Strongly Agree':5}

cols = {
 'perf': 'Please indicate your level of agreement with each statement. [Riding performance (acceleration, top speed) is comparable to a petrol motorcycle in the same price range.]',
 'range_adeq': 'Please indicate your level of agreement with each statement. [The battery range available today is adequate for my daily commute needs.]',
 'durability': 'Please indicate your level of agreement with each statement. [I am confident about battery durability over 4–5 years.]',
}

print("\n=== ONE-SAMPLE T-TESTS AGAINST NEUTRAL MIDPOINT (mu = 3) ===")
for key, col in cols.items():
    vals = df[col].map(scale_map).dropna()
    t, p = stats.ttest_1samp(vals, popmean=3)
    ci = stats.t.interval(0.95, len(vals)-1, loc=vals.mean(), scale=stats.sem(vals))
    print(f"{key}: n={len(vals)}, mean={vals.mean():.3f}, sd={vals.std(ddof=1):.3f}, t={t:.3f}, df={len(vals)-1}, p(two-tail)={p:.4f}, 95% CI={ci}")


import pandas as pd, numpy as np
from scipy import stats

df = pd.read_excel('EV_TwoWheelerResearch_.xlsx', sheet_name='User Responses')
price_col = "If your preferred electric motorbike's on-road price increased by 10% tomorrow, what would you most likely do?"
subsidy_col = 'Are you aware of any government subsidy or incentive (e.g., FAME-II, state EV subsidy) that reduces the price of an electric two-wheeler?'
channel_col = 'How would you prefer to purchase an electric motorbike?'
age_col = 'Age group'

def price_recode(x):
    return 'Price-sensitive' if x in ['Switch to a cheaper electric motorbike brand','Switch back to a petrol motorcycle'] else 'Price-tolerant'
def subsidy_recode(x):
    return 'Unaware' if x=='Not aware' else 'Aware'
def channel_recode(x):
    return 'Showroom' if x=='Visit a showroom, test ride, then buy in person' else 'Online/no pref'
def age_recode(x):
    return 'Under 35' if x in ['18–24','25–34'] else '35 and above'

df['price_grp'] = df[price_col].map(price_recode)
df['subsidy_grp'] = df[subsidy_col].map(subsidy_recode)
ct = pd.crosstab(df['subsidy_grp'], df['price_grp'])
print(ct)
odds, p_fisher = stats.fisher_exact(ct.values)
print(f"Fisher's exact p={p_fisher:.5f}, odds ratio={odds:.3f}")

df['channel_grp'] = df[channel_col].map(channel_recode)
df['age_grp'] = df[age_col].map(age_recode)
ct2 = pd.crosstab(df['age_grp'], df['channel_grp'])
print(ct2)
odds2, p_fisher2 = stats.fisher_exact(ct2.values)
print(f"Fisher's exact p={p_fisher2:.5f}, odds ratio={odds2:.3f}")

# simple OLS regression: WTP ~ durability confidence
from scipy.stats import linregress
wtp_col = 'Without referring to any specific brand, what is the maximum on-road price you would be willing to pay for an electric motorbike that meets your needs?'
durability_col = 'Please indicate your level of agreement with each statement. [I am confident about battery durability over 4–5 years.]'
wtp_order = {'Below ₹1.5 lakh':1, '₹1.5 – 2 lakh':2, '₹2 – 2.8 lakh':3, '₹2.8 – 4 lakh':4, 'Above ₹4 lakh — price is not a constraint for the right product':5}
scale_map = {'Strongly Disagree':1,'Disagree':2,'Neutral':3,'Agree':4,'Strongly Agree':5}
df['wtp_ord'] = df[wtp_col].map(wtp_order)
df['durability_ord'] = df[durability_col].map(scale_map)
sub = df[['wtp_ord','durability_ord']].dropna()
res = linregress(sub['durability_ord'], sub['wtp_ord'])
print(f"\nOLS: WTP_band = {res.intercept:.3f} + {res.slope:.3f}*durability_confidence")
print(f"R^2={res.rvalue**2:.3f}, p={res.pvalue:.5f}, n={len(sub)}, std_err={res.stderr:.3f}")


import pandas as pd, numpy as np
from scipy import stats

df = pd.read_excel('EV_TwoWheelerResearch_.xlsx', sheet_name='User Responses')

wtp_col = 'Without referring to any specific brand, what is the maximum on-road price you would be willing to pay for an electric motorbike that meets your needs?'
range_col = 'What is the minimum range per full charge you would need before an electric motorbike becomes a serious option for you?'
durability_col = 'Please indicate your level of agreement with each statement. [I am confident about battery durability over 4–5 years.]'
perf_col = 'Please indicate your level of agreement with each statement. [Riding performance (acceleration, top speed) is comparable to a petrol motorcycle in the same price range.]'
age_col = 'Age group'
occ_col = 'Occupation'

wtp_order = {'Below ₹1.5 lakh':1, '₹1.5 – 2 lakh':2, '₹2 – 2.8 lakh':3, '₹2.8 – 4 lakh':4, 'Above ₹4 lakh — price is not a constraint for the right product':5}
range_order = {'80 – 120 km':1, '120 – 150 km':2, '150 – 200 km':3, 'Above 200 km':4}
scale_map = {'Strongly Disagree':1,'Disagree':2,'Neutral':3,'Agree':4,'Strongly Agree':5}
age_order = {'18–24':1,'25–34':2,'35–44':3,'45–54':4,'55 and above':5}

df['wtp_ord'] = df[wtp_col].map(wtp_order)
df['range_ord'] = df[range_col].map(range_order)
df['durability_ord'] = df[durability_col].map(scale_map)
df['perf_ord'] = df[perf_col].map(scale_map)
df['age_ord'] = df[age_col].map(age_order)

print("=== ONE-WAY ANOVA: WTP band by Occupation ===")
groups = [g['wtp_ord'].values for _,g in df.groupby(occ_col)]
labels = df[occ_col].unique()
f, p = stats.f_oneway(*groups)
print("Occupation groups n:", df.groupby(occ_col)['wtp_ord'].count().to_dict())
print("Group means:", df.groupby(occ_col)['wtp_ord'].mean().round(2).to_dict())
print(f"F={f:.4f}, p={p:.4f}")
print("Critical F at 95%, df1=", len(groups)-1, "df2=", len(df)-len(groups), "=", stats.f.ppf(0.95, len(groups)-1, len(df)-len(groups)))

print("\n=== CORRELATION MATRIX + SIGNIFICANCE (pairwise, n varies by missingness) ===")
vars_ = ['wtp_ord','range_ord','durability_ord','perf_ord','age_ord']
sub = df[vars_].dropna()
print("n complete cases:", len(sub))
corr = sub.corr(method='pearson')
print(corr.round(3))

n = len(sub)
print(f"\ncritical t at 95% CI, df={n-2}:", stats.t.ppf(0.975, n-2))
for i,v1 in enumerate(vars_):
    for v2 in vars_[i+1:]:
        r = corr.loc[v1,v2]
        t = r*np.sqrt((n-2)/(1-r**2))
        p = 2*(1-stats.t.cdf(abs(t), n-2))
        sig = "SIGNIFICANT" if abs(t) > stats.t.ppf(0.975,n-2) else "not significant"
        print(f"{v1} vs {v2}: r={r:.3f}, t={t:.3f}, p={p:.4f} -> {sig}")


import pandas as pd, numpy as np
from scipy import stats

df = pd.read_excel('EV_TwoWheelerResearch_.xlsx', sheet_name='User Responses')
price_col = "If your preferred electric motorbike's on-road price increased by 10% tomorrow, what would you most likely do?"
durability_col = 'Please indicate your level of agreement with each statement. [I am confident about battery durability over 4–5 years.]'
age_col = 'Age group'
wtp_col = 'Without referring to any specific brand, what is the maximum on-road price you would be willing to pay for an electric motorbike that meets your needs?'

scale_map = {'Strongly Disagree':1,'Disagree':2,'Neutral':3,'Agree':4,'Strongly Agree':5}
wtp_order = {'Below ₹1.5 lakh':1, '₹1.5 – 2 lakh':2, '₹2 – 2.8 lakh':3, '₹2.8 – 4 lakh':4, 'Above ₹4 lakh — price is not a constraint for the right product':5}

df['durability_ord'] = df[durability_col].map(scale_map)
df['wtp_ord'] = df[wtp_col].map(wtp_order)
df['price_grp'] = df[price_col].apply(lambda x: 'Sensitive' if x in ['Switch to a cheaper electric motorbike brand','Switch back to a petrol motorcycle'] else 'Tolerant')
df['age_grp2'] = df[age_col].apply(lambda x: 'Under35' if x in ['18–24','25–34'] else '35plus')

for grp_col, label in [('price_grp','Price-sensitive vs tolerant'), ('age_grp2','Under 35 vs 35+')]:
    g1 = df[df[grp_col]==df[grp_col].unique()[0]]['durability_ord']
    g2 = df[df[grp_col]==df[grp_col].unique()[1]]['durability_ord']
    t, p = stats.ttest_ind(g1, g2, equal_var=True)
    print(f"{label}: n1={len(g1)} mean1={g1.mean():.2f}, n2={len(g2)} mean2={g2.mean():.2f}, t={t:.3f}, p={p:.4f}")

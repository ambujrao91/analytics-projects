# EV motorcycle survey: recodes the 25 responses into ordinal codes and 1/0 flags and writes
# recoded_data.json, which the workbook build scripts read.

import pandas as pd, json
df = pd.read_excel('EV_TwoWheelerResearch_.xlsx', sheet_name='User Responses')

wtp_col = 'Without referring to any specific brand, what is the maximum on-road price you would be willing to pay for an electric motorbike that meets your needs?'
range_col = 'What is the minimum range per full charge you would need before an electric motorbike becomes a serious option for you?'
durability_col = 'Please indicate your level of agreement with each statement. [I am confident about battery durability over 4–5 years.]'
perf_col = 'Please indicate your level of agreement with each statement. [Riding performance (acceleration, top speed) is comparable to a petrol motorcycle in the same price range.]'
range_adeq_col = 'Please indicate your level of agreement with each statement. [The battery range available today is adequate for my daily commute needs.]'
price_col = "If your preferred electric motorbike's on-road price increased by 10% tomorrow, what would you most likely do?"
baas_col = 'Would a Battery-as-a-Service / battery-subscription plan (lower upfront price, separate monthly battery fee) make you more likely to buy an electric motorbike?'
subsidy_col = 'Are you aware of any government subsidy or incentive (e.g., FAME-II, state EV subsidy) that reduces the price of an electric two-wheeler?'
channel_col = 'How would you prefer to purchase an electric motorbike?'
age_col = 'Age group'
occ_col = 'Occupation'
current_col = 'Current two-wheeler owned (if any)'

wtp_order = {'Below ₹1.5 lakh':1, '₹1.5 – 2 lakh':2, '₹2 – 2.8 lakh':3, '₹2.8 – 4 lakh':4, 'Above ₹4 lakh — price is not a constraint for the right product':5}
range_order = {'80 – 120 km':1, '120 – 150 km':2, '150 – 200 km':3, 'Above 200 km':4}
scale_map = {'Strongly Disagree':1,'Disagree':2,'Neutral':3,'Agree':4,'Strongly Agree':5}
age_order = {'18–24':1,'25–34':2,'35–44':3,'45–54':4,'55 and above':5}

def price_recode(x):
    re if x in ['Switch to a cheaper electric motorbike brand','Switch back to a petrol motorcycle'] else 0
def baas_recode(x):
    re if x in ['Yes, significantly more likely','Yes, somewhat more likely'] else 0
def subsidy_recode(x):
    re if x=='Not aware' else 1
def channel_recode(x):
    re if x=='Visit a showroom, test ride, then buy in person' else 0

rows = []
for i, r in df.iterrows():
    rows.append({
        'id': i+1,
        'age_grp': r[age_col],
        'age_ord': age_order.get(r[age_col]),
        'occupation': r[occ_col],
        'current_2w': r[current_col],
        'wtp_band': r[wtp_col],
        'wtp_ord': wtp_order.get(r[wtp_col]),
        'range_band': r[range_col],
        'range_ord': range_order.get(r[range_col]),
        'durability_band': r[durability_col],
        'durability_ord': scale_map.get(r[durability_col]),
        'perf_band': r[perf_col],
        'perf_ord': scale_map.get(r[perf_col]),
        'range_adeq_band': r[range_adeq_col],
        'range_adeq_ord': scale_map.get(r[range_adeq_col]),
        'price_reaction': r[price_col],
        'price_sensitive': price_recode(r[price_col]),
        'baas_reaction': r[baas_col],
        'baas_positive': baas_recode(r[baas_col]),
        'subsidy_reaction': r[subsidy_col],
        'subsidy_aware': subsidy_recode(r[subsidy_col]),
        'channel_reaction': r[channel_col],
        'channel_showroom': channel_recode(r[channel_col]),
    })

with open('recoded_data.json','w') as f:
    json.dump(rows, f, ensure_ascii=False, indent=1)
print(len(rows), "rows written")
print(rows[0])

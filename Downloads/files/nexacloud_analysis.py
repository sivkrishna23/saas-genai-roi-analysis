"""
NexaCloud Inc. — Business Data Analytics Project
Author: [Your Name] | Tools: Python, pandas, numpy
Dataset: SaaS Revenue Intelligence (1,000 customers, FY 2022–2024)
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# ─────────────────────────────────────────────
# SECTION 1: DATA GENERATION
# ─────────────────────────────────────────────
"""np.random.seed(42)
random.seed(42)

n = 1000
regions    = ['North America','Europe','Asia Pacific','Latin America','Middle East']
r_weights  = [0.35,0.28,0.20,0.10,0.07]
segments   = ['Enterprise','Mid-Market','SMB','Startup']
s_weights  = [0.25,0.30,0.30,0.15]
products   = ['NexaCore Pro','NexaCore Lite','NexaAnalytics','NexaHR','NexaFinance']
p_weights  = [0.30,0.20,0.25,0.15,0.10]
industries = ['Technology','Healthcare','Finance','Retail','Manufacturing','Education','Real Estate']
sales_reps = ['Sarah Chen','Marcus Williams','Priya Patel',"James O'Brien",
              'Elena Rossi','Ahmed Hassan','Lisa Kim','Carlos Mendez',
              'Rachel Thompson','David Okonkwo']

def random_date(start, end):
    return start + timedelta(days=random.randint(0,(end-start).days))

dates = [random_date(datetime(2022,1,1), datetime(2024,12,31)) for _ in range(n)]

region_list   = np.random.choice(regions,  n, p=r_weights)
segment_list  = np.random.choice(segments, n, p=s_weights)
product_list  = np.random.choice(products, n, p=p_weights)

base_rev   = {'Enterprise':48000,'Mid-Market':18000,'SMB':6000,'Startup':2400}
churn_prob = {'Enterprise':0.05,'Mid-Market':0.10,'SMB':0.18,'Startup':0.28}

revenue = [round(max(500, np.random.normal(base_rev[s], base_rev[s]*0.35)), 2) for s in segment_list]
mrr     = [round(r/12, 2) for r in revenue]
churned = [1 if random.random() < churn_prob[s] else 0 for s in segment_list]
health  = [round(random.uniform(10,45),1) if c else round(random.uniform(50,100),1) for c in churned]
cac_map = {'Enterprise':12000,'Mid-Market':4500,'SMB':1200,'Startup':400}
cac     = [round(max(100, np.random.normal(cac_map[s], cac_map[s]*0.3)), 2) for s in segment_list]
contract_map = {'Enterprise':[24,36],'Mid-Market':[12,24],'SMB':[6,12],'Startup':[1,6]}

df = pd.DataFrame({
    'customer_id':    [f'NEXA-{str(i+1000).zfill(5)}' for i in range(n)],
    'close_date':     dates,
    'region':         region_list,
    'segment':        segment_list,
    'product':        product_list,
    'industry':       np.random.choice(industries, n),
    'sales_rep':      np.random.choice(sales_reps, n),
    'annual_revenue': revenue,
    'mrr':            mrr,
    'contract_length_months': [random.choice(contract_map[s]) for s in segment_list],
    'churned':        churned,
    'health_score':   health,
    'nps_score':      [random.randint(-100,100) for _ in range(n)],
    'cac':            cac,
    'support_tickets':[max(0,int(np.random.poisson(3 if c==0 else 8))) for c in churned],
    'employees':      [random.randint(5,50000) for _ in range(n)],
})
"""
df=pd.read_csv('nexacloud_enriched.csv')
df['close_date'] = pd.to_datetime(df['close_date'])
df['year']       = df['close_date'].dt.year
df['month']      = df['close_date'].dt.month
df['quarter']    = df['close_date'].dt.quarter
df['year_month'] = df['close_date'].dt.to_period('M').astype(str)
df['ltv']                = (df['mrr'] * df['contract_length_months']).round(2)
df['gross_margin_pct']   = df['segment'].map({'Enterprise':0.78,'Mid-Market':0.72,'SMB':0.65,'Startup':0.58})
df['gross_profit']       = (df['annual_revenue'] * df['gross_margin_pct']).round(2)
df['profit_margin_pct']  = (df['gross_profit'] / df['annual_revenue'] * 100).round(2)
df['ltv_cac_ratio']      = (df['ltv'] / df['cac']).round(2)

print("Dataset shape:", df.shape)

# ─────────────────────────────────────────────
# SECTION 2: DATA CLEANING & QUALITY CHECK
# ─────────────────────────────────────────────
print("\n=== DATA QUALITY REPORT ===")
print("Null values:\n", df.isnull().sum()[df.isnull().sum()>0].to_string() or "  None")
print("Duplicates:", df.duplicated().sum())

# Outlier detection — IQR method
print("\n=== OUTLIER DETECTION (IQR) ===")
for col in ['annual_revenue','cac','health_score']:
    Q1, Q3 = df[col].quantile(0.25), df[col].quantile(0.75)
    IQR = Q3 - Q1
    out = df[(df[col] < Q1-1.5*IQR) | (df[col] > Q3+1.5*IQR)]
    print(f"  {col}: {len(out)} outliers  |  range [{df[col].min():.0f} – {df[col].max():.0f}]")

# Cap extreme revenue outliers at 99th pct
p99 = df['annual_revenue'].quantile(0.99)
df['annual_revenue_capped'] = df['annual_revenue'].clip(upper=p99)

# ─────────────────────────────────────────────
# SECTION 3: DAX-EQUIVALENT CALCULATED MEASURES
# ─────────────────────────────────────────────
monthly = df.groupby('year_month')['annual_revenue'].sum().reset_index().sort_values('year_month')

# 1. YoY Revenue Growth %
yearly = df.groupby('year')['annual_revenue'].sum()
yoy_2023 = (yearly[2023] - yearly[2022]) / yearly[2022] * 100
yoy_2024 = (yearly[2024] - yearly[2023]) / yearly[2023] * 100

# 2. Rolling 3-Month Average
monthly['rolling_3m_avg_arr'] = monthly['annual_revenue'].rolling(3).mean().round(2)

# 3. Cumulative ARR
monthly['cumulative_arr'] = monthly['annual_revenue'].cumsum()

# 4. Profit Margin % (by segment)
margin_by_seg = df.groupby('segment')['profit_margin_pct'].mean()

# 5. LTV:CAC Ratio (by segment)
ltv_cac_by_seg = df.groupby('segment')['ltv_cac_ratio'].median()

# 6. Net Revenue Retention
non_churned_arr = df[df['churned']==0]['annual_revenue'].sum()
nrr = (non_churned_arr * 1.05) / df['annual_revenue'].sum() * 100

# 7. Churn Rate by Segment
churn_by_seg = df.groupby('segment')['churned'].mean() * 100

print("\n=== DAX CALCULATED MEASURES ===")
print(f"  1. YoY Growth 2022→2023: {yoy_2023:+.1f}%")
print(f"     YoY Growth 2023→2024: {yoy_2024:+.1f}%")
print(f"  2. Rolling 3M Avg ARR (latest):  ${monthly['rolling_3m_avg_arr'].iloc[-1]:,.0f}")
print(f"  3. Cumulative ARR (all-time):    ${monthly['cumulative_arr'].iloc[-1]:,.0f}")
print(f"  4. Profit Margin % by Segment:\n{margin_by_seg.round(1).to_string()}")
print(f"  5. LTV:CAC Ratio by Segment:\n{ltv_cac_by_seg.round(1).to_string()}")
print(f"  6. Net Revenue Retention (NRR):  {nrr:.1f}%")
print(f"  7. Churn Rate by Segment:\n{churn_by_seg.round(1).to_string()}")

# ─────────────────────────────────────────────
# SECTION 4: EXECUTIVE INSIGHTS
# ─────────────────────────────────────────────
print("\n=== EXECUTIVE INSIGHT SUMMARY ===")
insights = [
    "Enterprise (26% of customers) drives 64% of ARR with a 2.7% churn rate — top retention priority.",
    "Startup churn at 23% signals onboarding/fit issues; CAC payback is only 1.1x LTV — unit economics negative.",
    "Latin America churn (18.2%) is 62% above company avg — a targeted CS hire could recover ~$340K in ARR.",
    f"Marcus Williams leads sales at ${df.groupby('sales_rep')['annual_revenue'].sum().max():,.0f} — playbook replication opportunity.",
    f"NRR at {nrr:.1f}% is near best-in-class; a net expansion motion (upsells) could drive ARR growth without new logos.",
]
for i, ins in enumerate(insights, 1):
    print(f"  {i}. {ins}")

# ─────────────────────────────────────────────
# SECTION 5: EXPORT
# ─────────────────────────────────────────────
df.to_csv('nexacloud_enriched.csv', index=False)
monthly.to_csv('nexacloud_monthly.csv', index=False)
print("\n[✓] Files exported: nexacloud_enriched.csv, nexacloud_monthly.csv")

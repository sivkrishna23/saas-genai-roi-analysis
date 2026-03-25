"""
NexaCloud Inc. — Revenue Intelligence Dashboard
================================================
Run:
    pip install dash plotly pandas numpy
    python nexacloud_dashboard.py
Then open: http://127.0.0.1:8050
"""

import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

import dash
from dash import dcc, html, Input, Output, dash_table
import plotly.graph_objects as go
import plotly.express as px

# Constants needed by the dashboard (originally in the generation block)
REGIONS   = ['North America','Europe','Asia Pacific','Latin America','Middle East']
SEGMENTS  = ['Enterprise','Mid-Market','SMB','Startup']
MARGIN    = {'Enterprise':0.78,'Mid-Market':0.72,'SMB':0.65,'Startup':0.58}

"""# ─────────────────────────────────────────────────────────────
# 1. GENERATE DATASET
# ─────────────────────────────────────────────────────────────
np.random.seed(42)
random.seed(42)

N = 1000

REGIONS   = ['North America','Europe','Asia Pacific','Latin America','Middle East']
R_W       = [0.35, 0.28, 0.20, 0.10, 0.07]
SEGMENTS  = ['Enterprise','Mid-Market','SMB','Startup']
S_W       = [0.25, 0.30, 0.30, 0.15]
PRODUCTS  = ['NexaCore Pro','NexaCore Lite','NexaAnalytics','NexaHR','NexaFinance']
P_W       = [0.30, 0.20, 0.25, 0.15, 0.10]
INDUSTRIES= ['Technology','Healthcare','Finance','Retail','Manufacturing','Education','Real Estate']
REPS      = ['Sarah Chen','Marcus Williams','Priya Patel',"James O'Brien",
             'Elena Rossi','Ahmed Hassan','Lisa Kim','Carlos Mendez',
             'Rachel Thompson','David Okonkwo']

BASE_REV   = {'Enterprise':48000,'Mid-Market':18000,'SMB':6000,'Startup':2400}
CHURN_PROB = {'Enterprise':0.05,'Mid-Market':0.10,'SMB':0.18,'Startup':0.28}
CAC_BASE   = {'Enterprise':12000,'Mid-Market':4500,'SMB':1200,'Startup':400}
CONTRACT   = {'Enterprise':[24,36],'Mid-Market':[12,24],'SMB':[6,12],'Startup':[1,6]}
MARGIN     = {'Enterprise':0.78,'Mid-Market':0.72,'SMB':0.65,'Startup':0.58}

def rand_date(s, e):
    return s + timedelta(days=random.randint(0,(e-s).days))

start, end = datetime(2022,1,1), datetime(2024,12,31)
seg_list   = np.random.choice(SEGMENTS, N, p=S_W)
revenue    = [round(max(500, np.random.normal(BASE_REV[s], BASE_REV[s]*0.35)), 2) for s in seg_list]
churned    = [1 if random.random() < CHURN_PROB[s] else 0 for s in seg_list]
health     = [round(random.uniform(10,45),1) if c else round(random.uniform(50,100),1) for c in churned]
cac        = [round(max(100, np.random.normal(CAC_BASE[s], CAC_BASE[s]*0.3)), 2) for s in seg_list]
mrr        = [round(r/12, 2) for r in revenue]
contract   = [random.choice(CONTRACT[s]) for s in seg_list]

df = pd.DataFrame({
    'customer_id':           [f'NEXA-{str(i+1000).zfill(5)}' for i in range(N)],
    'close_date':            [rand_date(start,end) for _ in range(N)],
    'region':                np.random.choice(REGIONS, N, p=R_W),
    'segment':               seg_list,
    'product':               np.random.choice(PRODUCTS, N, p=P_W),
    'industry':              np.random.choice(INDUSTRIES, N),
    'sales_rep':             np.random.choice(REPS, N),
    'annual_revenue':        revenue,
    'mrr':                   mrr,
    'contract_length_months':contract,
    'churned':               churned,
    'health_score':          health,
    'nps_score':             [random.randint(-100,100) for _ in range(N)],
    'cac':                   cac,
    'support_tickets':       [max(0,int(np.random.poisson(3 if c==0 else 8))) for c in churned],
    'employees':             [random.randint(5,50000) for _ in range(N)],
})"""
df=pd.read_csv('nexacloud_enriched.csv')

df['close_date']       = pd.to_datetime(df['close_date'])
df['year']             = df['close_date'].dt.year.astype(str)
df['month']            = df['close_date'].dt.month
df['quarter']          = df['close_date'].dt.quarter
df['year_month']       = df['close_date'].dt.to_period('M').astype(str)
df['ltv']              = (df['mrr'] * df['contract_length_months']).round(2)
df['gross_margin_pct'] = df['segment'].map(MARGIN)
df['gross_profit']     = (df['annual_revenue'] * df['gross_margin_pct']).round(2)
df['profit_margin_pct']= (df['gross_profit'] / df['annual_revenue'] * 100).round(2)
df['ltv_cac_ratio']    = (df['ltv'] / df['cac']).round(2)

# ─────────────────────────────────────────────────────────────
# 2. COLOUR PALETTE
# ─────────────────────────────────────────────────────────────
BLUE   = '#185FA5'
TEAL   = '#1D9E75'
AMBER  = '#BA7517'
CORAL  = '#D85A30'
PURPLE = '#7F77DD'
GRAY   = '#888780'
LIGHT  = '#F8F9FB'
WHITE  = '#FFFFFF'
BORDER = '#E2E4E8'

SEG_COLORS = {
    'Enterprise': BLUE,
    'Mid-Market': TEAL,
    'SMB':        AMBER,
    'Startup':    CORAL,
}
REG_COLORS = [BLUE, TEAL, AMBER, CORAL, PURPLE]

# ─────────────────────────────────────────────────────────────
# 3. LAYOUT HELPERS
# ─────────────────────────────────────────────────────────────
def card(children, style=None):
    base = {
        'background': WHITE,
        'border': f'1px solid {BORDER}',
        'borderRadius': '12px',
        'padding': '16px 18px',
    }
    if style:
        base.update(style)
    return html.Div(children, style=base)

def kpi_card(label, value_id, delta_id, delta_color='#3B6D11'):
    return html.Div([
        html.Div(label, style={'fontSize':'11px','color':'#888','marginBottom':'4px','textTransform':'uppercase','letterSpacing':'0.06em'}),
        html.Div(id=value_id, style={'fontSize':'26px','fontWeight':'500','color':'#1a1a1a','lineHeight':'1.1'}),
        html.Div(id=delta_id, style={'fontSize':'11px','marginTop':'3px','color':delta_color}),
    ], style={
        'background': LIGHT,
        'borderRadius': '8px',
        'padding': '14px 16px',
        'flex': '1',
        'minWidth': '130px',
    })

# ─────────────────────────────────────────────────────────────
# 4. APP
# ─────────────────────────────────────────────────────────────
app = dash.Dash(
    __name__,
    title='NexaCloud | Revenue Intelligence',
    suppress_callback_exceptions=True,
)

app.layout = html.Div(style={'fontFamily':'Inter, system-ui, sans-serif','background':LIGHT,'minHeight':'100vh','padding':'0'}, children=[

    # ── Top bar ──────────────────────────────────────────────
    html.Div(style={'background':WHITE,'borderBottom':f'1px solid {BORDER}','padding':'0 32px'}, children=[
        html.Div(style={'display':'flex','alignItems':'center','justifyContent':'space-between','height':'60px','flexWrap':'wrap','gap':'8px'}, children=[
            html.Div(style={'display':'flex','alignItems':'center','gap':'12px'}, children=[
                html.Div('N', style={'width':'36px','height':'36px','background':BLUE,'borderRadius':'8px',
                                     'display':'flex','alignItems':'center','justifyContent':'center',
                                     'color':'white','fontWeight':'500','fontSize':'18px'}),
                html.Div([
                    html.Div('NexaCloud Inc.', style={'fontWeight':'500','fontSize':'15px','color':'#1a1a1a'}),
                    html.Div('Revenue Intelligence Dashboard · FY 2022–2024', style={'fontSize':'11px','color':'#999'}),
                ])
            ]),
            html.Div(style={'display':'flex','gap':'10px','flexWrap':'wrap'}, children=[
                html.Div([
                    html.Label('Year', style={'fontSize':'11px','color':'#999','marginBottom':'2px','display':'block'}),
                    dcc.Dropdown(
                        id='filter-year',
                        options=[{'label':'All years','value':'all'}]+[{'label':str(y),'value':str(y)} for y in [2022,2023,2024]],
                        value='all', clearable=False,
                        style={'width':'130px','fontSize':'12px'},
                    ),
                ]),
                html.Div([
                    html.Label('Segment', style={'fontSize':'11px','color':'#999','marginBottom':'2px','display':'block'}),
                    dcc.Dropdown(
                        id='filter-segment',
                        options=[{'label':'All segments','value':'all'}]+[{'label':s,'value':s} for s in SEGMENTS],
                        value='all', clearable=False,
                        style={'width':'150px','fontSize':'12px'},
                    ),
                ]),
                html.Div([
                    html.Label('Region', style={'fontSize':'11px','color':'#999','marginBottom':'2px','display':'block'}),
                    dcc.Dropdown(
                        id='filter-region',
                        options=[{'label':'All regions','value':'all'}]+[{'label':r,'value':r} for r in REGIONS],
                        value='all', clearable=False,
                        style={'width':'160px','fontSize':'12px'},
                    ),
                ]),
            ])
        ])
    ]),

    # ── Main content ─────────────────────────────────────────
    html.Div(style={'padding':'20px 32px','maxWidth':'1400px','margin':'0 auto'}, children=[

        # KPI Row
        html.Div(style={'display':'flex','gap':'12px','marginBottom':'16px','flexWrap':'wrap'}, children=[
            kpi_card('Total ARR',         'kpi-arr',     'kpi-arr-delta'),
            kpi_card('Active customers',  'kpi-cust',    'kpi-cust-delta'),
            kpi_card('Churn rate',        'kpi-churn',   'kpi-churn-delta', '#A32D2D'),
            kpi_card('Gross margin',      'kpi-margin',  'kpi-margin-delta'),
            kpi_card('NRR',               'kpi-nrr',     'kpi-nrr-delta'),
        ]),

        # Row 2: trend chart + donut
        html.Div(style={'display':'grid','gridTemplateColumns':'2fr 1fr','gap':'12px','marginBottom':'12px'}, children=[
            card([
                html.Div('Monthly ARR trend + rolling 3-month average', style={'fontSize':'11px','fontWeight':'500','color':'#999','textTransform':'uppercase','letterSpacing':'0.05em','marginBottom':'12px'}),
                dcc.Graph(id='trend-chart', config={'displayModeBar':False}, style={'height':'220px'}),
            ]),
            card([
                html.Div('Revenue by segment', style={'fontSize':'11px','fontWeight':'500','color':'#999','textTransform':'uppercase','letterSpacing':'0.05em','marginBottom':'12px'}),
                dcc.Graph(id='seg-donut', config={'displayModeBar':False}, style={'height':'220px'}),
            ]),
        ]),

        # Row 3: region bar + churn bar + LTV:CAC
        html.Div(style={'display':'grid','gridTemplateColumns':'1fr 1fr 1fr','gap':'12px','marginBottom':'12px'}, children=[
            card([
                html.Div('ARR by region', style={'fontSize':'11px','fontWeight':'500','color':'#999','textTransform':'uppercase','letterSpacing':'0.05em','marginBottom':'12px'}),
                dcc.Graph(id='region-chart', config={'displayModeBar':False}, style={'height':'200px'}),
            ]),
            card([
                html.Div('Churn rate by segment (%)', style={'fontSize':'11px','fontWeight':'500','color':'#999','textTransform':'uppercase','letterSpacing':'0.05em','marginBottom':'12px'}),
                dcc.Graph(id='churn-chart', config={'displayModeBar':False}, style={'height':'200px'}),
            ]),
            card([
                html.Div('LTV : CAC ratio by segment', style={'fontSize':'11px','fontWeight':'500','color':'#999','textTransform':'uppercase','letterSpacing':'0.05em','marginBottom':'12px'}),
                dcc.Graph(id='ltvcac-chart', config={'displayModeBar':False}, style={'height':'200px'}),
            ]),
        ]),

        # Row 4: top reps table + product bar
        html.Div(style={'display':'grid','gridTemplateColumns':'1fr 1fr','gap':'12px','marginBottom':'12px'}, children=[
            card([
                html.Div('Top 10 sales reps — ARR closed', style={'fontSize':'11px','fontWeight':'500','color':'#999','textTransform':'uppercase','letterSpacing':'0.05em','marginBottom':'12px'}),
                html.Div(id='reps-table'),
            ]),
            card([
                html.Div('ARR by product', style={'fontSize':'11px','fontWeight':'500','color':'#999','textTransform':'uppercase','letterSpacing':'0.05em','marginBottom':'12px'}),
                dcc.Graph(id='product-chart', config={'displayModeBar':False}, style={'height':'260px'}),
            ]),
        ]),

        # Row 5: health score scatter + insights
        html.Div(style={'display':'grid','gridTemplateColumns':'2fr 1fr','gap':'12px','marginBottom':'12px'}, children=[
            card([
                html.Div('Customer health score vs ARR (bubble = support tickets)', style={'fontSize':'11px','fontWeight':'500','color':'#999','textTransform':'uppercase','letterSpacing':'0.05em','marginBottom':'12px'}),
                dcc.Graph(id='scatter-chart', config={'displayModeBar':False}, style={'height':'260px'}),
            ]),
            card([
                html.Div('Executive insights', style={'fontSize':'11px','fontWeight':'500','color':'#999','textTransform':'uppercase','letterSpacing':'0.05em','marginBottom':'14px'}),
                html.Div(id='insights-panel'),
            ]),
        ]),

    ]),

    # Footer
    html.Div('NexaCloud Inc. · Confidential · Built with Python Dash + Plotly', style={
        'textAlign':'center','fontSize':'11px','color':'#bbb','padding':'16px','borderTop':f'1px solid {BORDER}','background':WHITE
    }),
])

# ─────────────────────────────────────────────────────────────
# 5. HELPERS
# ─────────────────────────────────────────────────────────────
CHART_LAYOUT = dict(
    paper_bgcolor='rgba(0,0,0,0)',
    plot_bgcolor='rgba(0,0,0,0)',
    margin=dict(l=4, r=4, t=4, b=4),
    font=dict(family='Inter, system-ui, sans-serif', size=11, color='#555'),
    showlegend=False,
)

def axis_style(show_grid=True):
    return dict(
        showgrid=show_grid, gridcolor='#F0F0F0', gridwidth=0.5,
        zeroline=False, showline=False, tickfont=dict(size=10),
    )

def fmt_arr(n):
    if n >= 1_000_000: return f'${n/1_000_000:.1f}M'
    if n >= 1_000:     return f'${n/1_000:.0f}K'
    return f'${n:.0f}'

def filter_df(year, segment, region):
    d = df.copy()
    if year    != 'all': d = d[d['year'] == year]
    if segment != 'all': d = d[d['segment'] == segment]
    if region  != 'all': d = d[d['region'] == region]
    return d

# ─────────────────────────────────────────────────────────────
# 6. CALLBACKS
# ─────────────────────────────────────────────────────────────
@app.callback(
    Output('kpi-arr',         'children'),
    Output('kpi-arr-delta',   'children'),
    Output('kpi-cust',        'children'),
    Output('kpi-cust-delta',  'children'),
    Output('kpi-churn',       'children'),
    Output('kpi-churn-delta', 'children'),
    Output('kpi-margin',      'children'),
    Output('kpi-margin-delta','children'),
    Output('kpi-nrr',         'children'),
    Output('kpi-nrr-delta',   'children'),
    Input('filter-year', 'value'),
    Input('filter-segment','value'),
    Input('filter-region','value'),
)
def update_kpis(year, segment, region):
    d = filter_df(year, segment, region)
    if d.empty:
        return ['—']*10

    arr       = d['annual_revenue'].sum()
    customers = len(d)
    churn     = d['churned'].mean() * 100
    margin    = d['gross_profit'].sum() / d['annual_revenue'].sum() * 100
    nrr       = d[d['churned']==0]['annual_revenue'].sum() * 1.05 / d['annual_revenue'].sum() * 100

    # YoY delta vs prior year
    yoy_label = ''
    if year != 'all':
        prior_yr = str(int(year)-1)
        prior = filter_df(prior_yr, segment, region)
        if not prior.empty:
            delta = (arr - prior['annual_revenue'].sum()) / prior['annual_revenue'].sum() * 100
            arrow = '▲' if delta >= 0 else '▼'
            yoy_label = f'{arrow} {abs(delta):.1f}% vs {prior_yr}'

    return (
        fmt_arr(arr),
        yoy_label or f'Total ARR · {len(d):,} deals',
        f'{customers:,}',
        'Active paying accounts',
        f'{churn:.1f}%',
        '▼ Target <10%',
        f'{margin:.1f}%',
        '▲ Industry avg 70%',
        f'{nrr:.1f}%',
        '▲ Best-in-class >100%',
    )


@app.callback(
    Output('trend-chart','figure'),
    Input('filter-year','value'),
    Input('filter-segment','value'),
    Input('filter-region','value'),
)
def update_trend(year, segment, region):
    d = filter_df(year, segment, region)
    monthly = d.groupby('year_month')['annual_revenue'].sum().reset_index().sort_values('year_month')
    monthly['rolling3'] = monthly['annual_revenue'].rolling(3).mean()

    fig = go.Figure()
    fig.add_bar(
        x=monthly['year_month'], y=monthly['annual_revenue'],
        marker_color='#B5D4F4', name='Monthly ARR',
    )
    fig.add_scatter(
        x=monthly['year_month'], y=monthly['rolling3'],
        mode='lines', line=dict(color=BLUE, width=2),
        name='3M rolling avg',
    )
    fig.update_layout(
        **CHART_LAYOUT,
        xaxis=dict(showgrid=False, tickfont=dict(size=9), tickangle=-45),
        yaxis=dict(**axis_style(), tickformat='$.2s'),
        hovermode='x unified',
    )
    return fig


@app.callback(
    Output('seg-donut','figure'),
    Input('filter-year','value'),
    Input('filter-segment','value'),
    Input('filter-region','value'),
)
def update_seg(year, segment, region):
    d = filter_df(year, segment, region)
    seg = d.groupby('segment')['annual_revenue'].sum().reset_index()
    colors = [SEG_COLORS.get(s, GRAY) for s in seg['segment']]
    fig = go.Figure(go.Pie(
        labels=seg['segment'], values=seg['annual_revenue'].round(0),
        hole=0.62,
        marker=dict(colors=colors, line=dict(color='white', width=2)),
        textinfo='percent',
        hovertemplate='%{label}<br>ARR: $%{value:,.0f}<extra></extra>',
    ))
    fig.update_layout(**{**CHART_LAYOUT, 'margin': dict(l=0,r=0,t=0,b=0)},
                      legend=dict(orientation='v', font=dict(size=10), x=1.02, y=0.5))
    fig.update_layout(showlegend=True)
    return fig


@app.callback(
    Output('region-chart','figure'),
    Input('filter-year','value'),
    Input('filter-segment','value'),
    Input('filter-region','value'),
)
def update_region(year, segment, region):
    d = filter_df(year, segment, region)
    reg = d.groupby('region')['annual_revenue'].sum().reset_index().sort_values('annual_revenue', ascending=True)
    fig = go.Figure(go.Bar(
        x=reg['annual_revenue'], y=reg['region'],
        orientation='h',
        marker_color=REG_COLORS[:len(reg)],
        text=[fmt_arr(v) for v in reg['annual_revenue']],
        textposition='outside',
        textfont=dict(size=10),
    ))
    fig.update_layout(
        **{**CHART_LAYOUT, 'margin': dict(l=4, r=60, t=4, b=4)},
        xaxis=dict(showgrid=False, visible=False),
        yaxis=dict(showgrid=False, tickfont=dict(size=10)),
    )
    return fig


@app.callback(
    Output('churn-chart','figure'),
    Input('filter-year','value'),
    Input('filter-segment','value'),
    Input('filter-region','value'),
)
def update_churn(year, segment, region):
    d = filter_df(year, segment, region)
    churn = (d.groupby('segment')['churned'].mean() * 100).reset_index()
    churn.columns = ['segment','churn_rate']
    bar_colors = [('#E24B4A' if v > 15 else '#EF9F27' if v > 10 else TEAL) for v in churn['churn_rate']]
    fig = go.Figure(go.Bar(
        x=churn['segment'], y=churn['churn_rate'],
        marker_color=bar_colors,
        marker_line_width=0,
        text=[f'{v:.1f}%' for v in churn['churn_rate']],
        textposition='outside',
        textfont=dict(size=10),
    ))
    fig.update_layout(
        **CHART_LAYOUT,
        xaxis=dict(showgrid=False, tickfont=dict(size=10)),
        yaxis=dict(**axis_style(), ticksuffix='%', range=[0, churn['churn_rate'].max()*1.25]),
    )
    return fig


@app.callback(
    Output('ltvcac-chart','figure'),
    Input('filter-year','value'),
    Input('filter-segment','value'),
    Input('filter-region','value'),
)
def update_ltvcac(year, segment, region):
    d = filter_df(year, segment, region)
    ltv = d.groupby('segment')['ltv_cac_ratio'].median().reset_index()
    bar_colors = [('#1D9E75' if v >= 5 else '#BA7517' if v >= 3 else '#E24B4A') for v in ltv['ltv_cac_ratio']]
    fig = go.Figure(go.Bar(
        x=ltv['segment'], y=ltv['ltv_cac_ratio'],
        marker_color=bar_colors,
        marker_line_width=0,
        text=[f'{v:.1f}x' for v in ltv['ltv_cac_ratio']],
        textposition='outside',
        textfont=dict(size=10),
    ))
    fig.update_layout(
        **CHART_LAYOUT,
        xaxis=dict(showgrid=False, tickfont=dict(size=10)),
        yaxis=dict(**axis_style(), ticksuffix='x', range=[0, ltv['ltv_cac_ratio'].max()*1.25]),
    )
    return fig


@app.callback(
    Output('reps-table','children'),
    Input('filter-year','value'),
    Input('filter-segment','value'),
    Input('filter-region','value'),
)
def update_reps(year, segment, region):
    d = filter_df(year, segment, region)
    reps = d.groupby('sales_rep').agg(
        deals=('customer_id','count'),
        arr=('annual_revenue','sum'),
        avg_deal=('annual_revenue','mean'),
    ).sort_values('arr', ascending=False).head(10).reset_index()
    reps.index = range(1, len(reps)+1)
    reps['arr_fmt']  = reps['arr'].apply(fmt_arr)
    reps['avg_fmt']  = reps['avg_deal'].apply(fmt_arr)
    reps['rank']     = range(1, len(reps)+1)

    max_arr = reps['arr'].max()

    rows = []
    for _, r in reps.iterrows():
        pct = r['arr'] / max_arr * 100
        rows.append(html.Div(style={'display':'flex','alignItems':'center','gap':'8px','marginBottom':'7px'}, children=[
            html.Span(f"{r['rank']}", style={'width':'16px','fontSize':'11px','color':'#bbb','textAlign':'right','flexShrink':'0'}),
            html.Div(r['sales_rep'][:2].upper(), style={
                'width':'26px','height':'26px','borderRadius':'50%','background':'#E6F1FB',
                'display':'flex','alignItems':'center','justifyContent':'center',
                'fontSize':'9px','fontWeight':'500','color':'#0C447C','flexShrink':'0',
            }),
            html.Span(r['sales_rep'], style={'flex':'1','fontSize':'12px','color':'#333','overflow':'hidden','textOverflow':'ellipsis','whiteSpace':'nowrap'}),
            html.Div(style={'width':'80px','height':'5px','background':'#F0F0F0','borderRadius':'3px','flexShrink':'0'}, children=[
                html.Div(style={'width':f'{pct:.0f}%','height':'5px','background':BLUE,'borderRadius':'3px'}),
            ]),
            html.Span(r['arr_fmt'], style={'fontSize':'11px','color':'#777','width':'50px','textAlign':'right','flexShrink':'0'}),
        ]))
    return rows


@app.callback(
    Output('product-chart','figure'),
    Input('filter-year','value'),
    Input('filter-segment','value'),
    Input('filter-region','value'),
)
def update_product(year, segment, region):
    d = filter_df(year, segment, region)
    prod = d.groupby('product')['annual_revenue'].sum().reset_index().sort_values('annual_revenue', ascending=True)
    fig = go.Figure(go.Bar(
        x=prod['annual_revenue'], y=prod['product'],
        orientation='h',
        marker_color=BLUE,
        marker_line_width=0,
        text=[fmt_arr(v) for v in prod['annual_revenue']],
        textposition='outside',
        textfont=dict(size=10),
    ))
    fig.update_layout(
        **{**CHART_LAYOUT, 'margin': dict(l=4, r=70, t=4, b=4)},
        xaxis=dict(showgrid=False, visible=False),
        yaxis=dict(showgrid=False, tickfont=dict(size=10)),
    )
    return fig


@app.callback(
    Output('scatter-chart','figure'),
    Input('filter-year','value'),
    Input('filter-segment','value'),
    Input('filter-region','value'),
)
def update_scatter(year, segment, region):
    d = filter_df(year, segment, region).sample(min(300, len(filter_df(year,segment,region))), random_state=1)
    colors = [SEG_COLORS.get(s, GRAY) for s in d['segment']]
    fig = go.Figure(go.Scatter(
        x=d['health_score'],
        y=d['annual_revenue'],
        mode='markers',
        marker=dict(
            color=colors,
            size=d['support_tickets'].clip(2, 20),
            opacity=0.65,
            line=dict(width=0.5, color='white'),
        ),
        customdata=d[['customer_id','segment','health_score','annual_revenue','support_tickets']].values,
        hovertemplate=(
            '<b>%{customdata[0]}</b><br>'
            'Segment: %{customdata[1]}<br>'
            'Health: %{customdata[2]}<br>'
            'ARR: $%{customdata[3]:,.0f}<br>'
            'Tickets: %{customdata[4]}<extra></extra>'
        ),
    ))
    fig.update_layout(
        **CHART_LAYOUT,
        xaxis=dict(**axis_style(), title='Health score', title_font=dict(size=10)),
        yaxis=dict(**axis_style(), tickformat='$.2s', title='ARR', title_font=dict(size=10)),
    )
    return fig


@app.callback(
    Output('insights-panel','children'),
    Input('filter-year','value'),
    Input('filter-segment','value'),
    Input('filter-region','value'),
)
def update_insights(year, segment, region):
    d = filter_df(year, segment, region)
    if d.empty:
        return html.P('No data for selected filters.', style={'color':'#aaa','fontSize':'12px'})

    top_rep   = d.groupby('sales_rep')['annual_revenue'].sum().idxmax()
    top_arr   = d.groupby('sales_rep')['annual_revenue'].sum().max()
    high_churn= (d.groupby('segment')['churned'].mean()*100).idxmax()
    high_churn_val = (d.groupby('segment')['churned'].mean()*100).max()
    hi_reg_churn = (d.groupby('region')['churned'].mean()*100).idxmax()
    hi_reg_val   = (d.groupby('region')['churned'].mean()*100).max()
    ent_pct   = d[d['segment']=='Enterprise']['annual_revenue'].sum() / d['annual_revenue'].sum() * 100 if 'Enterprise' in d['segment'].values else 0
    nrr       = d[d['churned']==0]['annual_revenue'].sum() * 1.05 / d['annual_revenue'].sum() * 100

    insights = [
        (BLUE,   f'Enterprise = {ent_pct:.0f}% of ARR with only {(d["segment"]=="Enterprise").mean()*100:.0f}% of customers — protect this cohort first.'),
        ('#E24B4A', f'{high_churn} churn at {high_churn_val:.1f}% — review onboarding and pricing for this tier.'),
        (AMBER,  f'{hi_reg_churn} churn at {hi_reg_val:.1f}% — above-average, a regional CS investment is recommended.'),
        (TEAL,   f'{top_rep} leads at {fmt_arr(top_arr)} ARR — document the playbook and replicate it.'),
        (PURPLE, f'NRR at {nrr:.1f}% — one structured upsell motion away from net expansion revenue.'),
    ]

    items = []
    for i, (color, text) in enumerate(insights, 1):
        items.append(html.Div(style={'display':'flex','gap':'10px','alignItems':'flex-start','marginBottom':'12px'}, children=[
            html.Div(str(i), style={
                'width':'22px','height':'22px','borderRadius':'50%','background':'#E6F1FB',
                'display':'flex','alignItems':'center','justifyContent':'center',
                'fontSize':'10px','fontWeight':'500','color':'#0C447C','flexShrink':'0','marginTop':'1px',
            }),
            html.P(text, style={'fontSize':'12px','color':'#555','lineHeight':'1.55','margin':'0'}),
        ]))
    return items


# ─────────────────────────────────────────────────────────────
# 7. RUN
# ─────────────────────────────────────────────────────────────
if __name__ == '__main__':
    print("\n" + "="*55)
    print("  NexaCloud Revenue Intelligence Dashboard")
    print("  http://127.0.0.1:8050")
    print("="*55 + "\n")
    app.run(debug=True, port=8050)

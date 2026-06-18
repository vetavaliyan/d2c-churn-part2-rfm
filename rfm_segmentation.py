import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings('ignore')

sns.set_style('whitegrid')
pd.set_option('display.max_columns', 50)
pd.set_option('display.max_rows', 100)

print('=== Loading Data ===')
rfm = pd.read_csv('../data/rfm_modeling_snapshot.csv')
intervention = pd.read_csv('../data/intervention_history.csv')

# Merge
base = rfm.merge(intervention[['customer_id','last_campaign_received','last_campaign_cost','manual_priority_bucket']], 
                 on='customer_id', how='left')
print(f'Base shape: {base.shape}')
print(f'Churn rate: {base["churn_next_60d"].mean()*100:.1f}%')

print('\n=== RFM Score Computation ===')
# Reverse recency (lower recency = better) so higher score = better for all R,F,M
r_labels = [5,4,3,2,1]  # 5 = most recent
f_labels = [1,2,3,4,5]  # 5 = most frequent
m_labels = [1,2,3,4,5]  # 5 = highest monetary

base['R_rank'] = pd.qcut(base['recency_days'].rank(method='first'), 5, labels=r_labels).astype(int)
base['F_rank'] = pd.qcut(base['frequency_180d'].rank(method='first'), 5, labels=f_labels).astype(int)
base['M_rank'] = pd.qcut(base['monetary_180d'].rank(method='first'), 5, labels=m_labels).astype(int)

base['RFM_score'] = base['R_rank'] + base['F_rank'] + base['M_rank']
print(f'RFM score range: {base["RFM_score"].min()} to {base["RFM_score"].max()}')
print(f'\nRFM Score distribution:')
print(base['RFM_score'].value_counts().sort_index())

print('\n=== Incorporating Non-RFM Signals ===')
# Normalize non-RFM signals to 0-1 scale
signals = pd.DataFrame()
signals['ticket_risk'] = (base['ticket_count_90d'] > 0).astype(float)
signals['return_risk'] = (base['return_rate_180d'] > 0.2).astype(float)  # >20% return rate
signals['web_risk'] = (base['sessions_30d'] == 0).astype(float)  # no web activity
signals['campaign_risk'] = (base['campaign_clicks_30d'] == 0).astype(float)  # no campaign engagement
signals['priority_risk'] = base['manual_priority_bucket'].map({'high': 1.0, 'medium': 0.5, 'low': 0.0}).fillna(0)
signals['recency_risk'] = (base['recency_days'] > 90).astype(float)

base['risk_score'] = signals.mean(axis=1)
print(f'Risk score range: {base["risk_score"].min():.2f} to {base["risk_score"].max():.2f}')

print('\n=== Segment Definition ===')
# Combine RFM and risk into segments
def assign_segment(row):
    rfm = row['RFM_score']
    risk = row['risk_score']
    
    if rfm >= 13 and risk < 0.2:
        return 'Champions'
    elif rfm >= 11 and risk < 0.3:
        return 'Loyal Customers'
    elif rfm >= 8 and rfm <= 12 and risk < 0.4:
        return 'Potential Loyalists'
    elif rfm >= 8 and rfm <= 12 and risk >= 0.4:
        return 'At-Risk Active'  
    elif rfm >= 5 and rfm <= 7 and risk < 0.3:
        return 'Low Value - Low Risk'
    elif rfm >= 5 and rfm <= 7 and risk >= 0.3:
        return 'Low Value - At Risk'
    elif rfm <= 4 and risk < 0.3:
        return 'Dormant'
    elif rfm <= 4 and risk >= 0.3:
        return 'Lost'
    elif risk >= 0.6:
        return 'Critical'
    elif rfm >= 13:
        return 'Champions'
    else:
        return 'Needs Attention'

base['segment'] = base.apply(assign_segment, axis=1)

# Verify all customers assigned
print(f'Segment distribution:')
print(base['segment'].value_counts())

# Segment overview stats
seg_stats = base.groupby('segment').agg(
    count=('customer_id', 'count'),
    churn_rate=('churn_next_60d', 'mean'),
    avg_rfm=('RFM_score', 'mean'),
    avg_risk=('risk_score', 'mean'),
    avg_recency=('recency_days', 'mean'),
    avg_frequency=('frequency_180d', 'mean'),
    avg_monetary=('monetary_180d', 'mean'),
    avg_tickets=('ticket_count_90d', 'mean'),
    avg_return_rate=('return_rate_180d', 'mean')
).round(2)
print('\n=== Segment Profiles ===')
print(seg_stats.to_string())

# Save segment profiles
seg_stats.to_csv('outputs/segment_profiles.csv')

print('\n=== Chart 1: Segment Size & Churn Rate ===')
fig = make_subplots(rows=1, cols=2, 
                    subplot_titles=('Customers per Segment', 'Churn Rate by Segment'),
                    specs=[[{'type':'bar'},{'type':'bar'}]])
seg_sorted = seg_stats.sort_values('count', ascending=False)
colors = ['#2ecc71','#27ae60','#3498db','#f39c12','#e67e22','#e74c3c','#c0392b','#9b59b6','#95a5a6','#1abc9c']

fig.add_trace(go.Bar(x=seg_sorted.index, y=seg_sorted['count'],
                     marker_color=colors[:len(seg_sorted)],
                     text=seg_sorted['count']), 1, 1)
fig.update_xaxes(tickangle=45, row=1, col=1)

churn_sorted = seg_stats.sort_values('churn_rate', ascending=True)
fig.add_trace(go.Bar(x=churn_sorted.index, y=churn_sorted['churn_rate']*100,
                     marker_color=colors[:len(churn_sorted)],
                     text=churn_sorted['churn_rate'].apply(lambda x: f'{x*100:.1f}%')), 1, 2)
fig.update_xaxes(tickangle=45, row=1, col=2)
fig.update_layout(title='Segment Overview: Size and Churn Rate', height=500, width=1200)
fig.write_html('outputs/segment_overview.html')
print('  Saved: outputs/segment_overview.html')

print('\n=== Chart 2: RFM Score vs Risk Bubble ===')
fig = go.Figure()
for seg in base['segment'].unique():
    mask = base['segment'] == seg
    fig.add_trace(go.Scatter(
        x=base.loc[mask, 'RFM_score'] + np.random.normal(0, 0.3, mask.sum()),
        y=base.loc[mask, 'risk_score'] + np.random.normal(0, 0.02, mask.sum()),
        mode='markers',
        name=seg,
        marker=dict(size=6, opacity=0.6),
        text=base.loc[mask, 'customer_id'],
        hovertemplate='Customer: %{text}<br>RFM: %{x:.0f}<br>Risk: %{y:.2f}'
    ))
fig.update_layout(title='Customer Segmentation: RFM Score vs Risk Score',
                  xaxis_title='RFM Score (3-15)',
                  yaxis_title='Risk Score (0-1)',
                  height=600, width=1000)
fig.write_html('outputs/rfm_vs_risk_bubble.html')
print('  Saved: outputs/rfm_vs_risk_bubble.html')

print('\n=== Chart 3: Segment Radar (avg metrics) ===')
categories = ['Recency', 'Frequency', 'Monetary', 'Low Risk', 'Low Tickets']
fig = go.Figure()
radar_data = base.groupby('segment').agg(
    recency_norm=('recency_days', lambda x: 1 - x.mean()/max(base['recency_days'])),
    freq_norm=('frequency_180d', 'mean'),
    mon_norm=('monetary_180d', 'mean'),
    risk_norm=('risk_score', lambda x: 1 - x.mean()),
    ticket_norm=('ticket_count_90d', lambda x: 1 - min(x.mean()/5, 1))
).round(2)
# Normalize to 0-1
for col in ['freq_norm', 'mon_norm']:
    radar_data[col] = (radar_data[col] - radar_data[col].min()) / (radar_data[col].max() - radar_data[col].min() + 0.001)

for seg in radar_data.index:
    values = radar_data.loc[seg].tolist()
    values += values[:1]
    fig.add_trace(go.Scatterpolar(r=values, theta=categories + [categories[0]],
                                  fill='toself', name=seg))
fig.update_layout(title='Segment Profiles (Normalized Metrics)',
                  polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
                  height=600, width=800)
fig.write_html('outputs/segment_radar.html')
print('  Saved: outputs/segment_radar.html')

print('\n=== Retention Strategy per Segment ===')
strategies = {
    'Champions': {
        'description': 'Highest value, lowest risk',
        'action': 'VIP program, early access, referral rewards, exclusive previews',
        'channel': 'Email + SMS',
        'priority': 'Low touch, automate loyalty perks'
    },
    'Loyal Customers': {
        'description': 'High RFM, low risk',
        'action': 'Tier upgrade nudges, subscription prompts, bundle deals',
        'channel': 'Email',
        'priority': 'Maintain engagement with personalized recs'
    },
    'Potential Loyalists': {
        'description': 'Medium RFM, moderate risk',
        'action': 'Win-back offers, category expansion, loyalty enrollment',
        'channel': 'Email + Retargeting',
        'priority': 'Push to loyal segment within 30 days'
    },
    'At-Risk Active': {
        'description': 'Recent buyers but showing risk signals',
        'action': 'Personalized check-in, discount on next purchase, expedited shipping',
        'channel': 'Email + SMS + Push',
        'priority': 'High - intervene within 7 days'
    },
    'Low Value - Low Risk': {
        'description': 'Occasional buyers, low engagement',
        'action': 'Re-engagement drip series, category discovery, price drops',
        'channel': 'Email',
        'priority': 'Medium - automated nurture'
    },
    'Low Value - At Risk': {
        'description': 'Low value + multiple risk signals',
        'action': 'Last-chance offer, survey to understand pain points',
        'channel': 'Email',
        'priority': 'Evaluate cost-to-retain vs expected LTV'
    },
    'Dormant': {
        'description': 'Very low RFM, but low risk signals',
        'action': 'Strong win-back campaign, big discount, new arrivals alert',
        'channel': 'Email + Retargeting',
        'priority': 'One final outreach attempt'
    },
    'Lost': {
        'description': 'Low RFM + high risk, likely gone',
        'action': 'Reactivation only if high historical value; otherwise suppress',
        'channel': 'Minimal',
        'priority': 'Low - accept churn'
    },
    'Critical': {
        'description': 'High risk across all signals',
        'action': 'Immediate manual outreach, root cause analysis, special offer',
        'channel': 'Phone + Email',
        'priority': 'Immediate - manual intervention required'
    },
    'Needs Attention': {
        'description': 'Unclassified edge cases',
        'action': 'Manual review of profile and history',
        'channel': 'TBD',
        'priority': 'Review individually'
    }
}

strategy_rows = []
for seg, strat in sorted(strategies.items()):
    if seg in seg_stats.index:
        cnt = seg_stats.loc[seg, 'count']
        churn = seg_stats.loc[seg, 'churn_rate']*100
        strategy_rows.append({
            'Segment': seg,
            'Customers': int(cnt),
            'Churn Rate': f'{churn:.1f}%',
            'Strategy': strat['action'],
            'Channel': strat['channel'],
            'Priority': strat['priority']
        })

strat_df = pd.DataFrame(strategy_rows)
print(strat_df.to_string(index=False))
strat_df.to_csv('outputs/retention_strategy.csv', index=False)

print('\n=== Manual Review Candidates (10+ customers) ===')
# Prioritize: high risk + unexpected behavior (low RFM but low churn rate, or high RFM but high churn)
manual_candidates = base[
    (base['risk_score'] >= 0.5) |  # high risk
    ((base['RFM_score'] >= 10) & (base['churn_next_60d'] == 1)) |  # high RFM but churned
    ((base['RFM_score'] <= 6) & (base['churn_next_60d'] == 0))  # low RFM but stayed (false negative prone)
].copy()

manual_candidates['review_reason'] = 'multiple_risk_signals'
manual_candidates.loc[(manual_candidates['RFM_score'] >= 10) & (manual_candidates['churn_next_60d'] == 1), 'review_reason'] = 'high_rfm_but_churned'
manual_candidates.loc[(manual_candidates['RFM_score'] <= 6) & (manual_candidates['churn_next_60d'] == 0), 'review_reason'] = 'low_rfm_but_stayed'
manual_candidates.loc[manual_candidates['risk_score'] >= 0.67, 'review_reason'] = 'critical_risk'

manual_candidates = manual_candidates.sort_values(['risk_score', 'RFM_score'], ascending=[False, True])

# Take top 15
top_manual = manual_candidates[['customer_id', 'segment', 'RFM_score', 'risk_score', 
                                 'churn_next_60d', 'recency_days', 'frequency_180d',
                                 'monetary_180d', 'ticket_count_90d', 'return_rate_180d',
                                 'sessions_30d', 'review_reason']].head(15)
print(top_manual.to_string(index=False))
top_manual.to_csv('outputs/manual_review_candidates.csv', index=False)

print(f'\nTotal manual review candidates identified: {len(manual_candidates)}')
print('Top 15 saved to outputs/manual_review_candidates.csv')

print('\n=== Summary Stats ===')
print(f'Segments created: {len(base["segment"].unique())}')
print(f'Total customers segmented: {len(base)}')
print(f'Manual review cases: {len(manual_candidates)}')
print(f'Segments with <10% churn: {(seg_stats["churn_rate"] < 0.1).sum()}')
print(f'Segments with >70% churn: {(seg_stats["churn_rate"] > 0.7).sum()}')

print('\nAll outputs saved to outputs/ folder.')

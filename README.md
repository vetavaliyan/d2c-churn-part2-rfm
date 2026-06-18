# Part 2: RFM Segmentation & Retention Strategy

## Files
- `rfm_segmentation.ipynb` — RFM computation, segment assignment, strategy, manual review
- `outputs/segments.csv` — All 2,400 customers with segment assignment and features
- `outputs/segment_profiles.csv` — Aggregated metrics per segment
- `retention_strategy.md` — Retention actions + budget prioritization
- `manual_review_cases.md` — 15 manual review cases with customer IDs and reasoning
- `requirements.txt` — Dependencies

## Charts (in `outputs/`)
1. `segment_overview.html` — Segment size + churn rate
2. `rfm_vs_risk_bubble.html` — All customers colored by segment
3. `segment_radar.html` — Normalized radar comparison

## Segments (8 total)
| Segment | Customers | Churn Rate | Priority |
|---------|-----------|-----------|----------|
| Champions | 363 | 8% | Low touch |
| Loyal Customers | 337 | 15% | Maintain |
| Potential Loyalists | 508 | 34% | 30-day push |
| At-Risk Active | 364 | 60% | Within 7 days |
| Low Value - Low Risk | 96 | 45% | Auto nurture |
| Low Value - At Risk | 399 | 78% | Evaluate LTV |
| Lost | 328 | 91% | Accept churn |
| Critical | 5 | 20% | Immediate |

## Setup

1. Place the dataset in a `data/` folder at the same level as this repo:
   ```
   parent/
   ├── data/              ← CSV files here
   └── part2-rfm/         ← this repo
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the notebook:
   ```bash
   jupyter notebook rfm_segmentation.ipynb
   ```

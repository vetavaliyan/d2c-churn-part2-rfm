# Manual Review Cases

These 15 customers require manual review because their RFM-risk profile contradicts their churn outcome or they exhibit extreme risk signals.

| # | Customer ID | Segment | RFM | Risk | Churned? | Key Signals | Recommended Action |
|---|-------------|---------|-----|------|----------|-------------|-------------------|
| 1 | CUST01259 | Low Value - At Risk | 7 | 1.00 | Yes | 100% return rate, 0 sessions, 1 ticket | Investigate return abuse. If legitimate issues, offer exchange not refund |
| 2 | CUST01661 | Low Value - At Risk | 5 | 0.83 | Yes | 100% return rate, 0 sessions, no tickets | Silent churner — check if email/SMS contact is valid before outreach |
| 3 | CUST00307 | Low Value - At Risk | 6 | 0.83 | Yes | 100% return rate, 0 sessions, 1 ticket | Return rate suggests dissatisfaction. Send targeted survey first |
| 4 | CUST01603 | Low Value - At Risk | 6 | 0.83 | Yes | 100% return rate, no tickets, 0 sessions | Low engagement across all channels. Likely lost cause |
| 5 | CUST02222 | At-Risk Active | 8 | 0.83 | Yes | 100% return, 7 sessions, 1 ticket | Paradox — lots of browsing but high returns. Check product fit issues |
| 6 | CUST00473 | At-Risk Active | 10 | 0.83 | Yes | 50% return, 0 sessions, no tickets | High RFM but no recent web activity. Check if they shop via marketplace |
| 7 | CUST01136 | At-Risk Active | 12 | 0.83 | **No** | 33% return, 1 session, 1 ticket | **False positive candidate** — high risk but didn't churn. Review what kept them |
| 8 | CUST02199 | At-Risk Active | 12 | 0.83 | Yes | 33% return, 3 sessions, 1 ticket | Similar profile to CUST01136 but churned. What was different? |
| 9 | CUST01563 | At-Risk Active | 12 | 0.75 | Yes | 50% return, 0 sessions, 1 ticket | Good past customer but disengaged recently. Call for feedback |
| 10 | CUST00036 | Critical | 13 | 0.75 | Yes | 25% return, 1 ticket, 4 orders | **High-value churn** — spent ₹1,737 but left. Top priority for manual phone outreach |
| 11 | CUST00332 | Critical | 13 | 0.75 | **No** | 50% return, 2 tickets, 2 orders | **False positive** — survived despite risk signals. Interview to understand loyalty factors |
| 12 | CUST00020 | Lost | 3 | 0.67 | Yes | 0 orders (monetary=₹0), 0 sessions, 368 days since signup | Signed up but never ordered. Was the onboarding broken? |
| 13 | CUST00063 | Lost | 3 | 0.67 | Yes | 0 orders, 0 sessions, 216 days since last visit | Disengaged very early. Check acquisition channel quality (Google Search) |
| 14 | CUST00159 | Lost | 3 | 0.67 | Yes | 0 orders, 0 sessions, 474 days | Oldest inactive. Accept churn unless high-value profile existed |
| 15 | CUST00259 | Lost | 3 | 0.67 | Yes | 0 orders, 0 sessions, 192 days | Similar to above — batch suppress |

## Review Protocol

1. Load customer in CRM and check full history (beyond pre-computed features)
2. Verify contact information is current before spending on outreach
3. For high-RFM churners (cases 6-10): assign to senior retention specialist
4. For lost/zero-order cases (12-15): suppress from active campaigns
5. Track manual review outcomes to improve automated segmentation rules

# Data Quality Report

Snapshot date used for feature cutoffs: **2025-09-30**. Target: `churn_next_60d`.

## Dataset Inventory
| dataset               |   rows |   columns |   duplicate_rows |   missing_cells |   missing_pct |
|:----------------------|-------:|----------:|-----------------:|----------------:|--------------:|
| customers             |   2400 |         9 |                0 |            1787 |        0.0827 |
| orders                |  10009 |        10 |                0 |              80 |        0.0008 |
| support_tickets       |   1921 |         8 |                0 |               0 |        0      |
| web_events_snapshot   |   2400 |        10 |                0 |               0 |        0      |
| campaign_events       |      0 |         6 |                0 |               0 |        0      |
| intervention_history  |   2400 |         5 |                0 |               0 |        0      |
| labels                |   2400 |         4 |                0 |               0 |        0      |
| rfm_modeling_snapshot |   2400 |        29 |                0 |            1386 |        0.0199 |

## Join Audit
| dataset              |   customer_ids |   ids_not_in_customers |   customers_without_record |
|:---------------------|---------------:|-----------------------:|---------------------------:|
| orders               |           2400 |                      0 |                          0 |
| support_tickets      |           1247 |                      0 |                       1153 |
| web_events_snapshot  |           2400 |                      0 |                          0 |
| labels               |           2400 |                      0 |                          0 |
| intervention_history |           2400 |                      0 |                          0 |

## Specific Issues
- Future/post-snapshot orders excluded from model inputs: **1872**.
- Invalid order quantity or amount rows: **0**.
- Duplicate-like raw support ticket rows: **0**.
- Missing values should be handled by feature-specific rules: zero for absent behavior counts, median/explicit unknown for model imputation, and no target-window activity as input.

## Treatment Recommendations
- Keep post-snapshot records only for label validation or later monitoring, never as model features.
- Investigate invalid order rows before using financial totals for budget allocation.
- Deduplicate support tickets using `ticket_id` and retain reopen/escalation indicators.
- Track customer IDs missing from labels separately; they cannot be supervised training rows.

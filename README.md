# D2C Churn Intelligence - Part 1

Data audit, exploratory analysis, churn-risk hypotheses, and business memo.

## Run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python eda_audit.py
```

Or open `eda_audit.ipynb` and run the single notebook cell.

## Data

Raw CSVs are stored in `data/raw`. Snapshot date is read from `churn_labels.csv` and feature cutoffs are enforced at that date.

## Outputs

- `outputs/data_quality_report.md`
- `outputs/business_memo.md`
- `outputs/churn_risk_hypotheses.md`
- `outputs/charts/*.png`
- `outputs/audited_customer_feature_table.csv`

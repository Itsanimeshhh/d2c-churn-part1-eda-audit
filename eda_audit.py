from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from churn_data import SNAPSHOT_DATE, build_feature_table, load_data

sns.set_theme(style="whitegrid")
ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"
CHARTS = OUT / "charts"
OUT.mkdir(exist_ok=True)
CHARTS.mkdir(parents=True, exist_ok=True)


def savefig(name: str) -> None:
    plt.tight_layout()
    plt.savefig(CHARTS / name, dpi=160, bbox_inches="tight")
    plt.close()


def table_md(df: pd.DataFrame, n: int = 12) -> str:
    return df.head(n).to_markdown(index=False)


def main() -> None:
    data = load_data(ROOT / "data/raw")
    customers = data["customers"]
    orders = data["orders"]
    tickets = data["support_tickets"]
    web = data["web_events_snapshot"] if data.get("web_events_snapshot") is not None else data["web_events"]
    labels = data["labels"]
    interventions = data["intervention_history"]

    labels["snapshot_date"] = pd.to_datetime(labels["snapshot_date"])
    snapshot = pd.to_datetime(labels["snapshot_date"].mode()[0]) if "snapshot_date" in labels else SNAPSHOT_DATE
    features = build_feature_table(customers, orders, tickets, web, data["campaign_events"], snapshot)
    model_df = features.merge(labels[["customer_id", "churn_next_60d", "split"]], on="customer_id", how="left")
    model_df.to_csv(OUT / "audited_customer_feature_table.csv", index=False)

    quality_rows = []
    for name, df in data.items():
        if df is None:
            continue
        quality_rows.append({
            "dataset": name,
            "rows": len(df),
            "columns": df.shape[1],
            "duplicate_rows": int(df.duplicated().sum()),
            "missing_cells": int(df.isna().sum().sum()),
            "missing_pct": round(float(df.isna().sum().sum() / max(df.size, 1)), 4),
        })
    quality = pd.DataFrame(quality_rows)

    join_rows = []
    base_ids = set(customers["customer_id"])
    for name, df in {
        "orders": orders,
        "support_tickets": tickets,
        "web_events_snapshot": web,
        "labels": labels,
        "intervention_history": interventions,
    }.items():
        ids = set(df["customer_id"]) if "customer_id" in df else set()
        join_rows.append({
            "dataset": name,
            "customer_ids": len(ids),
            "ids_not_in_customers": len(ids - base_ids),
            "customers_without_record": len(base_ids - ids),
        })
    joins = pd.DataFrame(join_rows)

    orders["order_date"] = pd.to_datetime(orders["order_date"], errors="coerce")
    future_orders = orders[orders["order_date"] > snapshot]
    invalid_orders = orders[(orders.get("gross_amount", orders.get("order_amount")) <= 0) | (orders["quantity"] <= 0)]

    churn_rate = model_df["churn_next_60d"].mean()
    churn_by_recency = model_df.assign(
        recency_band=pd.cut(model_df["recency_days"], [-1, 30, 60, 90, 180, 9999],
                            labels=["0-30", "31-60", "61-90", "91-180", "181+"])
    ).groupby("recency_band", observed=True)["churn_next_60d"].agg(["count", "mean"]).reset_index()
    churn_by_tickets = model_df.assign(
        complaint_band=pd.cut(model_df["support_tickets_90d"], [-1, 0, 1, 2, 99],
                              labels=["0", "1", "2", "3+"])
    ).groupby("complaint_band", observed=True)["churn_next_60d"].agg(["count", "mean"]).reset_index()
    churn_by_returns = model_df.assign(
        return_band=pd.cut(model_df["return_rate"], [-.01, 0, .2, .5, 1],
                           labels=["0", "0-20%", "20-50%", "50%+"])
    ).groupby("return_band", observed=True)["churn_next_60d"].agg(["count", "mean"]).reset_index()
    churn_by_activity = model_df.assign(
        activity_band=pd.cut(model_df["web_events_30d"], [-1, 0, 2, 6, 999],
                             labels=["0", "1-2", "3-6", "7+"])
    ).groupby("activity_band", observed=True)["churn_next_60d"].agg(["count", "mean"]).reset_index()
    churn_by_discount = model_df.assign(
        discount_band=pd.qcut(model_df["avg_discount_pct"], 4, duplicates="drop")
    ).groupby("discount_band", observed=True)["churn_next_60d"].agg(["count", "mean"]).reset_index()
    churn_by_segment = model_df.groupby(["loyalty_tier"], observed=True)["churn_next_60d"].agg(["count", "mean"]).reset_index()

    plt.figure(figsize=(6, 4))
    sns.countplot(data=model_df, x="churn_next_60d")
    plt.title("Churn Label Distribution")
    savefig("01_churn_distribution.png")

    plt.figure(figsize=(7, 4))
    sns.barplot(data=churn_by_recency, x="recency_band", y="mean")
    plt.title("Churn Rate by Recency Band")
    plt.ylabel("Churn rate")
    savefig("02_churn_by_recency.png")

    plt.figure(figsize=(7, 4))
    sns.barplot(data=churn_by_tickets, x="complaint_band", y="mean")
    plt.title("Churn Rate by Recent Support Tickets")
    plt.ylabel("Churn rate")
    savefig("03_churn_by_support.png")

    plt.figure(figsize=(7, 4))
    sns.barplot(data=churn_by_returns, x="return_band", y="mean")
    plt.title("Churn Rate by Return Rate")
    plt.ylabel("Churn rate")
    savefig("04_churn_by_returns.png")

    plt.figure(figsize=(7, 4))
    sns.barplot(data=churn_by_activity, x="activity_band", y="mean")
    plt.title("Churn Rate by 30-Day Web/App Activity")
    plt.ylabel("Churn rate")
    savefig("05_churn_by_activity.png")

    plt.figure(figsize=(8, 4))
    sns.barplot(data=churn_by_segment, x="loyalty_tier", y="mean")
    plt.title("Churn Rate by Loyalty Tier")
    plt.ylabel("Churn rate")
    savefig("06_churn_by_loyalty.png")

    data_quality = f"""# Data Quality Report

Snapshot date used for feature cutoffs: **{snapshot.date()}**. Target: `churn_next_60d`.

## Dataset Inventory
{quality.to_markdown(index=False)}

## Join Audit
{joins.to_markdown(index=False)}

## Specific Issues
- Future/post-snapshot orders excluded from model inputs: **{len(future_orders)}**.
- Invalid order quantity or amount rows: **{len(invalid_orders)}**.
- Duplicate-like raw support ticket rows: **{int(tickets.duplicated().sum())}**.
- Missing values should be handled by feature-specific rules: zero for absent behavior counts, median/explicit unknown for model imputation, and no target-window activity as input.

## Treatment Recommendations
- Keep post-snapshot records only for label validation or later monitoring, never as model features.
- Investigate invalid order rows before using financial totals for budget allocation.
- Deduplicate support tickets using `ticket_id` and retain reopen/escalation indicators.
- Track customer IDs missing from labels separately; they cannot be supervised training rows.
"""
    (OUT / "data_quality_report.md").write_text(data_quality)

    hypotheses = f"""# Churn-Risk Hypotheses

Overall churn rate: **{churn_rate:.1%}**.

## 1. Long recency indicates churn risk
Chart: `outputs/charts/02_churn_by_recency.png`

{table_md(churn_by_recency)}

Customers whose last purchase is farther from the snapshot show higher churn rates. This supports prioritizing win-back journeys before the customer becomes fully dormant.

## 2. Recent support friction raises churn risk
Chart: `outputs/charts/03_churn_by_support.png`

{table_md(churn_by_tickets)}

Recent support tickets are a strong operational warning signal. These customers may need service recovery before an offer.

## 3. Returns and poor product fit are retention risks
Chart: `outputs/charts/04_churn_by_returns.png`

{table_md(churn_by_returns)}

Higher return-rate bands suggest dissatisfaction or product mismatch, so education and replacement recommendations may beat pure discounts.

## 4. Low recent web/app activity predicts disengagement
Chart: `outputs/charts/05_churn_by_activity.png`

{table_md(churn_by_activity)}

Customers with no or very low sessions need reactivation messaging, while active browsers may need cart and category nudges.

## 5. Discount dependency may separate margin-risk customers
Table:

{table_md(churn_by_discount)}

High average discount users should not automatically receive deeper discounts. They need margin-aware testing against bundles, loyalty points, or education content.

## 6. Loyalty tier changes intervention economics
Chart: `outputs/charts/06_churn_by_loyalty.png`

{table_md(churn_by_segment)}

Tier-level churn rates should be read together with value. A lower churn rate segment may still deserve attention if expected revenue is high.
"""
    (OUT / "churn_risk_hypotheses.md").write_text(hypotheses)

    memo = f"""# Business Memo

Before launching a retention campaign, the brand should avoid blanket discounts and first separate service recovery, product-fit, and disengagement problems.

Priority investigations:

1. Customers with long purchase recency and recent support tickets should be reviewed for service failures before any coupon is sent.
2. Return-heavy customers need product-fit diagnosis by category, skin type, ratings, and delivery experience.
3. Discount-dependent customers should be tested with margin-safe offers such as bundles, samples, loyalty points, or replenishment reminders.
4. Customers with active browsing but no purchase need cart/category nudges, not generic win-back treatment.
5. Intervention history should be connected to later churn and margin outcomes so the team learns which retention actions actually pay back.

The first campaign should use a capped budget, hold out a control group, and measure incremental retention, gross margin, complaint reduction, and unsubscribe rates.
"""
    (OUT / "business_memo.md").write_text(memo)

    print("Generated Part 1 outputs in", OUT)


if __name__ == "__main__":
    main()

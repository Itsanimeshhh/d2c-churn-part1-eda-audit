# Churn-Risk Hypotheses

Overall churn rate: **47.0%**.

## 1. Long recency indicates churn risk
Chart: `outputs/charts/02_churn_by_recency.png`

| recency_band   |   count |     mean |
|:---------------|--------:|---------:|
| 0-30           |     699 | 0.11731  |
| 31-60          |     441 | 0.303855 |
| 61-90          |     361 | 0.457064 |
| 91-180         |     597 | 0.78727  |
| 181+           |     302 | 0.913907 |

Customers whose last purchase is farther from the snapshot show higher churn rates. This supports prioritizing win-back journeys before the customer becomes fully dormant.

## 2. Recent support friction raises churn risk
Chart: `outputs/charts/03_churn_by_support.png`

| complaint_band   |   count |     mean |
|:-----------------|--------:|---------:|
| 0                |    1902 | 0.505783 |
| 1                |     449 | 0.351893 |
| 2                |      46 | 0.152174 |
| 3+               |       3 | 0        |

Recent support tickets are a strong operational warning signal. These customers may need service recovery before an offer.

## 3. Returns and poor product fit are retention risks
Chart: `outputs/charts/04_churn_by_returns.png`

| return_band   |   count |     mean |
|:--------------|--------:|---------:|
| 0             |    1932 | 0.469979 |
| 0-20%         |     199 | 0.341709 |
| 20-50%        |     209 | 0.507177 |
| 50%+          |      60 | 0.75     |

Higher return-rate bands suggest dissatisfaction or product mismatch, so education and replacement recommendations may beat pure discounts.

## 4. Low recent web/app activity predicts disengagement
Chart: `outputs/charts/05_churn_by_activity.png`

| activity_band   |   count |     mean |
|:----------------|--------:|---------:|
| 0               |     190 | 0.663158 |
| 1-2             |     592 | 0.638514 |
| 3-6             |     771 | 0.487678 |
| 7+              |     847 | 0.291617 |

Customers with no or very low sessions need reactivation messaging, while active browsers may need cart and category nudges.

## 5. Discount dependency may separate margin-risk customers
Table:

| discount_band   |   count |     mean |
|:----------------|--------:|---------:|
| (-0.001, 0.217] |     603 | 0.461028 |
| (0.217, 0.28]   |     620 | 0.451613 |
| (0.28, 0.34]    |     591 | 0.460237 |
| (0.34, 0.64]    |     586 | 0.506826 |

High average discount users should not automatically receive deeper discounts. They need margin-aware testing against bundles, loyalty points, or education content.

## 6. Loyalty tier changes intervention economics
Chart: `outputs/charts/06_churn_by_loyalty.png`

| loyalty_tier   |   count |     mean |
|:---------------|--------:|---------:|
| Gold           |     319 | 0.407524 |
| Platinum       |     105 | 0.371429 |
| Silver         |     590 | 0.488136 |

Tier-level churn rates should be read together with value. A lower churn rate segment may still deserve attention if expected revenue is high.

# Olist late delivery and review score analysis

**Question:** how often do orders arrive late, how much does it hurt review scores, and what should the business do?

## Main findings
- 6.8% of 96,470 delivered orders arrived late
- Late orders average **2.27 stars** against **4.29** for on-time orders (difference 2.02, 95% CI 1.98 to 2.06, p < 0.001)
- Late rates peaked in March 2018 (19.0%), with spikes in November 2017 and February 2018
- Maranhão (MA) has the highest late rate (17.4%); Rio de Janeiro (RJ) has the most late orders (about 1,500)

![Dashboard](dashboard.png)
![Late rate by month](late_by_month.png)

## Recommendation
Focus on RJ and the busy months: plan extra delivery capacity and test longer delivery estimates in high-delay states. See `ab_test_design.md` (a proposed design; the test was not run).

## Model
A logistic regression predicts late delivery using only information known when the order is placed, with a time-based train/validation/test split.

| Measure | Test result |
|---|---|
| PR-AUC | 0.076 (random guessing 0.035) |
| Recall | 43.3% |
| Precision | 6.3% |

The model beats random guessing but is not accurate enough for automatic action. The late rate fell from 9.9% in validation to 3.5% in test, so the newest period behaves differently.

## Limits
The link between lateness and low reviews is strong, but this analysis does not prove lateness alone causes it.

## How to run
1. Download the [Olist dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) into `data/` (the scripts expect `data/data/`)
2. `pip install pandas numpy matplotlib seaborn scipy scikit-learn statsmodels`
3. Run `day1.py`, `day2.py`, `day3.py` and `sample_size.py` in order

## Files
- `daily_updates/`: a short note for each day
- `dashboard.pbix`: Power BI dashboard

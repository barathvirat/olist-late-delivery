"""Day 5: sample size for the proposed A/B test (metric: average review score)."""
import pandas as pd
from statsmodels.stats.power import TTestIndPower

df = pd.read_csv("orders_clean.csv")
sd = df["review_score"].dropna().std()
baseline = df["review_score"].mean()
print(f"Baseline review score: {baseline:.2f} (standard deviation {sd:.2f})")

for mde in [0.03, 0.05, 0.10]:  # smallest improvement we want to detect, in stars
    n = TTestIndPower().solve_power(effect_size=mde / sd, alpha=0.05, power=0.8,
                                    alternative="two-sided")
    print(f"To detect +{mde:.2f} stars: {int(round(n)):,} reviewed orders per group "
          f"({int(round(2 * n)):,} in total)")
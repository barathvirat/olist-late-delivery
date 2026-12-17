"""Day 2: where and when delays happen, and whether late orders get lower reviews."""
import sqlite3

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

df = pd.read_csv("orders_clean.csv")
con = sqlite3.connect("olist.db")
df.to_sql("orders_clean", con, if_exists="replace", index=False)

BY_STATE = """
SELECT customer_state,
       COUNT(*) AS orders,
       ROUND(100.0 * AVG(is_late), 1) AS late_pct
FROM orders_clean
GROUP BY customer_state
HAVING COUNT(*) >= 500
ORDER BY late_pct DESC
LIMIT 8
"""

BY_MONTH = """
SELECT strftime('%Y-%m', purchased_at) AS month,
       COUNT(*) AS orders,
       ROUND(100.0 * AVG(is_late), 1) AS late_pct
FROM orders_clean
GROUP BY month
HAVING COUNT(*) >= 500
ORDER BY month
"""

print("Worst states:\n", pd.read_sql(BY_STATE, con).to_string(index=False))
by_month = pd.read_sql(BY_MONTH, con)
print("\nBy month:\n", by_month.to_string(index=False))
con.close()

# Review scores: late vs on time
reviewed = df.dropna(subset=["review_score"])
late = reviewed.loc[reviewed["is_late"] == 1, "review_score"]
on_time = reviewed.loc[reviewed["is_late"] == 0, "review_score"]

diff = on_time.mean() - late.mean()
se = np.sqrt(on_time.var() / len(on_time) + late.var() / len(late))
# Scores are 1 to 5 and skewed, so use a rank-based test
p_value = stats.mannwhitneyu(on_time, late).pvalue

print(f"\nOn time: {on_time.mean():.2f} stars ({len(on_time)} orders)")
print(f"Late:    {late.mean():.2f} stars ({len(late)} orders)")
print(f"Difference: {diff:.2f}, 95% CI {diff - 1.96 * se:.2f} to {diff + 1.96 * se:.2f}")
print(f"Mann-Whitney p-value: {p_value:.3g}")

plt.figure(figsize=(10, 4))
plt.plot(by_month["month"], by_month["late_pct"], marker="o")
plt.title("Late delivery rate by purchase month")
plt.ylabel("Late orders (%)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("late_by_month.png", dpi=150)
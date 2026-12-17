"""Day 3: predict late delivery using only what is known when the order is placed."""
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, precision_recall_curve, precision_score, recall_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

df = pd.read_csv("orders_clean.csv", parse_dates=["purchased_at", "estimated_date"])
df = df.sort_values("purchased_at").reset_index(drop=True)

# Features available at order time (no delivered_at, no review_score)
df["promised_days"] = (df["estimated_date"] - df["purchased_at"]).dt.days
df["weekday"] = df["purchased_at"].dt.dayofweek
df["same_state"] = (df["customer_state"] == df["seller_state"]).astype(int)
df["category"] = df["category"].fillna("unknown")

CATEGORICAL = ["customer_state", "seller_state", "category"]
NUMERIC = ["weight_g", "n_items", "n_sellers", "total_price", "total_freight",
           "promised_days", "weekday", "same_state"]

# Split by time: oldest 60% train, next 20% validation, newest 20% test
a, b = int(len(df) * 0.6), int(len(df) * 0.8)
train, valid, test = df.iloc[:a], df.iloc[a:b], df.iloc[b:]
X = CATEGORICAL + NUMERIC
for name, part in [("Train", train), ("Validation", valid), ("Test", test)]:
    print(f"{name}: {len(part)} orders, {part['is_late'].mean():.1%} late")


def build(model):
    prep = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
        ("num", make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), NUMERIC),
    ])
    return make_pipeline(prep, model)


models = {
    "Logistic regression": build(LogisticRegression(max_iter=1000, class_weight="balanced")),
    "Random forest": build(RandomForestClassifier(
        n_estimators=200, min_samples_leaf=50, class_weight="balanced",
        random_state=42, n_jobs=-1)),
}

# Pick the model on validation data, not on test data
print("\nValidation PR-AUC")
scores = {}
for name, model in models.items():
    model.fit(train[X], train["is_late"])
    scores[name] = average_precision_score(valid["is_late"], model.predict_proba(valid[X])[:, 1])
    print(f"  {name}: {scores[name]:.3f}")

best_name = max(scores, key=scores.get)
best = models[best_name]

# Choose the decision threshold on validation data (highest F1)
p, r, t = precision_recall_curve(valid["is_late"], best.predict_proba(valid[X])[:, 1])
f1 = 2 * p[:-1] * r[:-1] / np.clip(p[:-1] + r[:-1], 1e-9, None)
threshold = t[f1.argmax()]

# Final check on the untouched test data
prob = best.predict_proba(test[X])[:, 1]
pred = (prob >= threshold).astype(int)
print(f"\nBest model: {best_name}")
print(f"Test PR-AUC: {average_precision_score(test['is_late'], prob):.3f} "
      f"(random guessing: {test['is_late'].mean():.3f})")
print(f"Precision: {precision_score(test['is_late'], pred, zero_division=0):.3f}")
print(f"Recall: {recall_score(test['is_late'], pred):.3f}")
print(f"Orders flagged: {pred.mean():.1%}")
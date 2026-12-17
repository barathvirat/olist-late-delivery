"""Day 1: load the Olist CSVs into SQLite and build one row per delivered order."""
import sqlite3
from pathlib import Path

import pandas as pd

DATA = Path("data/data")  # folder holding the unzipped Kaggle CSVs

TABLES = {
    "orders": "olist_orders_dataset.csv",
    "items": "olist_order_items_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "products": "olist_products_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
}

QUERY = """
WITH item_totals AS (          -- many items per order, so aggregate first
    SELECT order_id,
           COUNT(*) AS n_items,
           COUNT(DISTINCT seller_id) AS n_sellers,
           SUM(price) AS total_price,
           SUM(freight_value) AS total_freight
    FROM items
    GROUP BY order_id
),
first_item AS (                -- seller and product of the first item
    SELECT i.order_id, s.seller_state,
           p.product_category_name AS category,
           p.product_weight_g AS weight_g
    FROM items i
    LEFT JOIN sellers s ON s.seller_id = i.seller_id
    LEFT JOIN products p ON p.product_id = i.product_id
    WHERE i.order_item_id = 1
),
latest_review AS (             -- some orders have more than one review
    SELECT order_id, review_score
    FROM (
        SELECT order_id, review_score,
               ROW_NUMBER() OVER (
                   PARTITION BY order_id
                   ORDER BY review_answer_timestamp DESC
               ) AS rn
        FROM reviews
    )
    WHERE rn = 1
)
SELECT o.order_id,
       o.order_purchase_timestamp AS purchased_at,
       o.order_estimated_delivery_date AS estimated_date,
       o.order_delivered_customer_date AS delivered_at,
       c.customer_state,
       f.seller_state, f.category, f.weight_g,
       t.n_items, t.n_sellers, t.total_price, t.total_freight,
       r.review_score,
       CASE WHEN date(o.order_delivered_customer_date)
                 > date(o.order_estimated_delivery_date)
            THEN 1 ELSE 0 END AS is_late
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
JOIN item_totals t ON t.order_id = o.order_id
LEFT JOIN first_item f ON f.order_id = o.order_id
LEFT JOIN latest_review r ON r.order_id = o.order_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
"""


def main():
    con = sqlite3.connect("olist.db")
    for name, filename in TABLES.items():
        pd.read_csv(DATA / filename).to_sql(name, con, if_exists="replace", index=False)

    df = pd.read_sql(QUERY, con)
    con.close()

    assert df["order_id"].is_unique, "a join duplicated some orders"
    df.to_csv("orders_clean.csv", index=False)

    print("Shape:", df.shape)
    print(f"Late orders: {df['is_late'].mean():.1%}")
    print("\nMissing values:\n", df.isna().sum())


if __name__ == "__main__":
    main()

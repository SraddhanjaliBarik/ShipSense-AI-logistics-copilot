import pandas as pd

orders = pd.read_csv("data/olist_orders_dataset.csv",
                     parse_dates=["order_purchase_timestamp",
                                  "order_delivered_customer_date",
                                  "order_estimated_delivery_date"])
customers = pd.read_csv("data/olist_customers_dataset.csv")

delivered = orders[orders["order_status"] == "delivered"].dropna(
    subset=["order_delivered_customer_date"]).copy()

delivered["delay_days"] = (
    delivered["order_delivered_customer_date"]
    - delivered["order_estimated_delivery_date"]
).dt.days
delivered["is_late"] = delivered["delay_days"] > 0

df = delivered.merge(customers[["customer_id", "customer_state"]], on="customer_id")

print("Delivered orders:", len(df))
print("Late rate: {:.1f}%".format(100 * df["is_late"].mean()))

by_state = (df.groupby("customer_state")
              .agg(orders=("order_id", "count"),
                   late_rate_pct=("is_late", lambda s: round(100 * s.mean(), 1)))
              .query("orders >= 500")
              .sort_values("late_rate_pct", ascending=False))

print("\nWorst states (500+ orders):")
print(by_state.head(5))
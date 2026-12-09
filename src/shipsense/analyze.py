import pandas as pd

orders = pd.read_csv("data/olist_orders_dataset.csv",
                     parse_dates=["order_purchase_timestamp",
                                  "order_delivered_customer_date",
                                  "order_estimated_delivery_date"])

delivered = orders[orders["order_status"] == "delivered"].dropna(
    subset=["order_delivered_customer_date"]).copy()

delivered["delay_days"] = (
    delivered["order_delivered_customer_date"]
    - delivered["order_estimated_delivery_date"]
).dt.days
delivered["is_late"] = delivered["delay_days"] > 0

print("Delivered orders:", len(delivered))
print("Late rate: {:.1f}%".format(100 * delivered["is_late"].mean()))
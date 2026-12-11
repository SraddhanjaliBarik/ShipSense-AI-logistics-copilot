import os
from pathlib import Path

import pandas as pd
import psycopg
from dotenv import load_dotenv

load_dotenv()
BASE = Path(__file__).resolve().parents[1]

orders = pd.read_csv(
    BASE / "data" / "olist_orders_dataset.csv",
    parse_dates=["order_purchase_timestamp",
                 "order_delivered_customer_date",
                 "order_estimated_delivery_date"])
customers = pd.read_csv(BASE / "data" / "olist_customers_dataset.csv")

df = orders[orders["order_status"] == "delivered"].dropna(
    subset=["order_delivered_customer_date"]).copy()
df["delay_days"] = (df["order_delivered_customer_date"]
                    - df["order_estimated_delivery_date"]).dt.days
df["is_late"] = df["delay_days"] > 0
df = df.merge(customers[["customer_id", "customer_state"]], on="customer_id")

rows = [
    (r.order_id, r.order_purchase_timestamp.to_pydatetime(),
     r.order_delivered_customer_date.to_pydatetime(),
     r.order_estimated_delivery_date.to_pydatetime(),
     r.customer_state, int(r.delay_days), bool(r.is_late))
    for r in df.itertuples()
]

with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
    conn.execute("DROP TABLE IF EXISTS shipments")
    conn.execute("""
        CREATE TABLE shipments (
            order_id       TEXT PRIMARY KEY,
            purchase_ts    TIMESTAMP NOT NULL,
            delivered_ts   TIMESTAMP NOT NULL,
            estimated_ts   TIMESTAMP NOT NULL,
            customer_state CHAR(2) NOT NULL,
            delay_days     INT NOT NULL,
            is_late        BOOLEAN NOT NULL
        )""")
    with conn.cursor() as cur:
        with cur.copy("COPY shipments FROM STDIN") as copy:
            for row in rows:
                copy.write_row(row)
    conn.execute("CREATE INDEX ON shipments (customer_state, purchase_ts)")
    n, rate = conn.execute(
        "SELECT count(*), round(100.0 * avg(is_late::int), 1) FROM shipments"
    ).fetchone()
    print(f"Loaded {n} rows, late rate {rate}%")
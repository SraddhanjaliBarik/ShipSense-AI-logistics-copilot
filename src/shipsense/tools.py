import re
import pandas as pd

_STATE_RE = re.compile(r"^[A-Z]{2}$")


def _load():
    orders = pd.read_csv(
        "data/olist_orders_dataset.csv",
        parse_dates=["order_purchase_timestamp",
                     "order_delivered_customer_date",
                     "order_estimated_delivery_date"])
    customers = pd.read_csv("data/olist_customers_dataset.csv")
    df = orders[orders["order_status"] == "delivered"].dropna(
        subset=["order_delivered_customer_date"]).copy()
    df["delay_days"] = (df["order_delivered_customer_date"]
                        - df["order_estimated_delivery_date"]).dt.days
    df["is_late"] = df["delay_days"] > 0
    return df.merge(customers[["customer_id", "customer_state"]], on="customer_id")


DATA = _load()


def delay_summary(start: str, end: str, state: str | None = None) -> dict:
    """Late-delivery stats for orders purchased in [start, end)."""
    s, e = pd.Timestamp(start), pd.Timestamp(end)
    if not (s < e):
        raise ValueError("start must be before end")
    df = DATA[(DATA["order_purchase_timestamp"] >= s)
              & (DATA["order_purchase_timestamp"] < e)]
    if state is not None:
        state = state.upper()
        if not _STATE_RE.match(state):
            raise ValueError("invalid state")
        df = df[df["customer_state"] == state]
    n = len(df)
    late = int(df["is_late"].sum())
    return {
        "delivered": n,
        "late": late,
        "late_rate_pct": round(100 * late / n, 1) if n else None,
        "avg_days_late_when_late": (round(float(df.loc[df["is_late"], "delay_days"].mean()), 1)
                                    if late else None),
    }


if __name__ == "__main__":
    print(delay_summary("2018-03-01", "2018-04-01", "SP"))
    print(delay_summary("2018-03-01", "2018-04-01", "MA"))
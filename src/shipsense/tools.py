import re
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[2]  # project root (shipsense/)

_STATE_RE = re.compile(r"^[A-Z]{2}$")


def _load():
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


RATES = {
    "standard": [(3, 0.05), (7, 0.10), (10**6, 0.20)],
    "premium":  [(3, 0.10), (7, 0.20), (10**6, 0.30)],
}
CAP = 100.0


def compensation_estimate(days_late: int, order_value: float, tier: str = "standard") -> dict:
    """Credit owed for a late order. Pure math, no AI guessing money."""
    if tier not in RATES or not (0 <= days_late <= 365) or not (0 <= order_value <= 100_000):
        raise ValueError("invalid input")
    if days_late == 0:
        return {"credit": 0.0, "rate": 0.0}
    rate = next(r for limit, r in RATES[tier] if days_late <= limit)
    return {"days_late": days_late, "tier": tier, "rate": rate,
            "credit": round(min(order_value * rate, CAP), 2)}


if __name__ == "__main__":
    print(delay_summary("2018-03-01", "2018-04-01", "SP"))
    print(compensation_estimate(5, 150, "premium"))
    print(compensation_estimate(10, 5000, "premium"))
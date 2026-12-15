import os
import re
from datetime import date
from functools import lru_cache

import psycopg
from dotenv import load_dotenv
from fastembed import TextEmbedding

load_dotenv()

_STATE_RE = re.compile(r"^[A-Z]{2}$")


def _conn():
    return psycopg.connect(os.environ["APP_DATABASE_URL"])


def delay_summary(start: str, end: str, state: str | None = None) -> dict:
    """Late-delivery stats for orders purchased in [start, end)."""
    s, e = date.fromisoformat(start), date.fromisoformat(end)
    if not (s < e):
        raise ValueError("start must be before end")
    if state is not None:
        state = state.upper()
        if not _STATE_RE.match(state):
            raise ValueError("invalid state")
    with _conn() as conn:
        n, late, avg_late = conn.execute(
            """SELECT count(*),
                      count(*) FILTER (WHERE is_late),
                      round(avg(delay_days) FILTER (WHERE is_late), 1)
               FROM shipments
               WHERE purchase_ts >= %(s)s AND purchase_ts < %(e)s
                 AND (%(st)s::text IS NULL OR customer_state = %(st)s)""",
            {"s": s, "e": e, "st": state}).fetchone()
    return {
        "delivered": n,
        "late": late,
        "late_rate_pct": round(100 * late / n, 1) if n else None,
        "avg_days_late_when_late": float(avg_late) if avg_late is not None else None,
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
@lru_cache(maxsize=1)
def _embedder():
    return TextEmbedding("BAAI/bge-small-en-v1.5")


def search_policies(query: str, k: int = 3) -> list[dict]:
    """Semantic search over policy documents."""
    k = max(1, min(int(k), 5))
    vec = str([float(x) for x in next(iter(_embedder().embed([query[:1000]])))])
    with _conn() as conn:
        rows = conn.execute(
            """SELECT doc_title, section, content, 1 - (embedding <=> %s::vector)
               FROM policy_chunks ORDER BY embedding <=> %s::vector LIMIT %s""",
            (vec, vec, k)).fetchall()
    return [{"doc": r[0], "section": r[1], "content": r[2], "score": round(float(r[3]), 3)}
            for r in rows]


if __name__ == "__main__":
    print(delay_summary("2018-03-01", "2018-04-01", "SP"))
    print(compensation_estimate(5, 150, "premium"))
    print(search_policies("What if a storm shuts the port?")[0]["section"])
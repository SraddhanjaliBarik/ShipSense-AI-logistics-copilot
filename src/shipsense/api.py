from fastapi import FastAPI, HTTPException, Query

import tools

app = FastAPI(title="ShipSense")


@app.get("/healthz")
def healthz():
    return {"ok": True}


@app.get("/delay_summary")
def delay_summary(start: str, end: str, state: str | None = None):
    try:
        return tools.delay_summary(start, end, state)
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.get("/search_policies")
def search_policies(q: str = Query(min_length=3, max_length=500)):
    return tools.search_policies(q)


@app.get("/compensation")
def compensation(days_late: int, order_value: float, tier: str = "standard"):
    try:
        return tools.compensation_estimate(days_late, order_value, tier)
    except ValueError as e:
        raise HTTPException(400, str(e))
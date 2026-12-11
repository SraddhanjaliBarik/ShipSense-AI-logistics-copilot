# ShipSense

AI copilot for shipment delays, combining SQL-style analytics and policy documents, exposed through MCP.

## What it does
- `delay_summary`: late-delivery stats by period and Brazilian state
- `compensation_estimate`: deterministic credit calculation (no LLM math)
- `get_policy`: SLA and compensation policy text
- Exposed as an MCP server and as an LLM agent

## Findings (Olist dataset, 96,470 delivered orders)
- Overall late rate: 6.8%
- Maranhão (MA) has the highest late rate among large states: 17.4%
- Rio de Janeiro (RJ): 12.1% across 12,350 orders

## Run it
    pip install -r requirements.txt
    python src/shipsense/tools.py
    python scripts/test_mcp.py
    pytest -q

## Security design
- The LLM never writes SQL or code; it only calls allow-listed tools
- All inputs are validated (state codes, date ranges, value limits)
- Money is computed by code, never by the model
- Secrets live in `.env`, which is git-ignored

## Data
Olist Brazilian E-commerce dataset (CC BY-NC-SA 4.0). Policy documents are synthetic.
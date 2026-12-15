# ShipSense

AI copilot for shipment delays: SQL analytics on 96k orders plus semantic search over policy documents, exposed through MCP.

## Architecture

    Olist CSVs -> load_data.py -> Postgres (Docker)
                                   |- shipments        (SQL facts)
    policies/*.md -> embed_policies.py -> policy_chunks (pgvector, local embeddings)
                                   |
                         tools.py (validated, parameterized)
                                   |- MCP server (stdio)
                                   '- LLM agent (agent.py)

## Tools
- `delay_summary`: late-delivery stats by date range and Brazilian state (SQL)
- `search_policies`: semantic search over policy sections (pgvector)
- `compensation_estimate`: deterministic credit calculation, no LLM math
- `get_policy`: full SLA policy text

## Findings (Olist, 96,470 delivered orders)
- Overall late rate: 6.8%
- Maranhao (MA) has the highest late rate among states with 500+ orders: 17.4%
- Rio de Janeiro (RJ): 12.1% across 12,350 orders
- Small samples mislead: MA in March 2018 shows 51% late, but on only 49 orders

## Evaluation
- Retrieval: hit@1 = 93% (13/14), hit@3 = 100% (14/14) on 14 questions over 7 policy sections
- Reconciliation: Postgres results match the original pandas analysis (2,971 orders, 9.4% late for SP in March 2018)
- 5 unit tests for input validation and compensation logic

## Security design
- The LLM never writes SQL; it calls allow-listed tools only
- All inputs validated; all SQL parameterized
- App connects as a read-only Postgres role with a 5s statement timeout
- Money is computed by code, never by the model
- Secrets live in `.env` (git-ignored)

## Run it
    docker run -d --name shipsense-pg -e POSTGRES_PASSWORD=devpassword -e POSTGRES_DB=logistics -p 5433:5432 pgvector/pgvector:pg16
    pip install -r requirements.txt
    python scripts/load_data.py
    python scripts/embed_policies.py
    pytest -q
    python evals/eval_retrieval.py
    python scripts/test_mcp.py

## Data
Olist Brazilian E-commerce dataset (CC BY-NC-SA 4.0). Policy documents are synthetic.
# ShipSense

![CI](https://github.com/SraddhanjaliBarik/ShipSense-AI-logistics-copilot/actions/workflows/ci.yml/badge.svg)

AI copilot for shipment delays: SQL analytics on 96k orders plus semantic search over policy documents, exposed through MCP and a REST API.

## Architecture

        Olist CSVs -> load_data.py -> Postgres (Docker)
         |                         |- shipments        (SQL facts)
         |
         '-> Databricks (bronze -> silver -> gold, quality gates)
             gold_shipments: verified parallel pipeline (96,470 rows, 6.8% late)

    policies/*.md -> embed_policies.py -> policy_chunks (pgvector, local embeddings)
                                   |
                         tools.py (validated, parameterized)
                                   |- MCP server (stdio)
                                   |- FastAPI service (Docker)
                                   '- LLM agent (agent.py, untested)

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
- 5 unit tests for input
- - Databricks ETL (bronze/silver/gold with 4 data-quality gates) reproduces the same 96,470 rows and 6.8% late rate as the pandas and Postgres paths

![Databricks run](docs/databricks_run.png)

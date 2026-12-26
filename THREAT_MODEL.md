# Threat Model

## Assets
- Shipment data (anonymized Olist orders)
- Database credentials and any API keys
- Compensation logic (money decisions)

## Trust boundaries
User -> API / MCP client -> tools.py -> Postgres (read-only role)
Policy documents -> embeddings -> LLM context (untrusted text)

## Threats and mitigations

| Threat | Mitigation | Evidence |
|---|---|---|
| SQL injection | Allow-listed tools, typed validation, parameterized queries | Request with `state=XX';DROP` returns HTTP 400 |
| LLM writes destructive SQL | The LLM never writes SQL, it only calls fixed tools | Tool list in `tools.py` |
| Data modification via the app | App uses `kb_app`, a read-only role with a 5s statement timeout | `DELETE` is rejected by the database |
| Indirect prompt injection via policy text | System prompt treats tool output as data; tools are read-only; no action tools; loop capped at 5 | Design review |
| LLM invents money amounts | `compensation_estimate` computes credits in code | Unit tests on tiers and cap |
| Credential leak | Secrets in `.env`, git-ignored; no keys in code or image | `git status` check before commits |
| Container compromise | Non-root user in the Dockerfile | Dockerfile |
| Vulnerable dependencies | Bandit in CI; run `pip-audit` before release | CI workflow |
| Cost or resource abuse | Statement timeout, query result limits, input length limits | `api.py`, role settings |

## Residual risks (honest list)
- The API has no authentication or per-user authorization yet. A production version needs it.
- The database password in `docker-compose.yml` is a development value.
- The pre-commit secret scan is not running locally because of an SSL issue on my machine. CI does not scan for secrets yet.
- Policies are synthetic and the evaluation set is small (14 questions).
- The LLM agent path (`agent.py`) is untested because it needs API credit.

## Privacy note
Olist data is anonymized. Real shipment data would be personal data under GDPR and would need a lawful basis, retention limits, EU-region processing and access logging.
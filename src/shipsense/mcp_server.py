from pathlib import Path

from mcp.server.fastmcp import FastMCP

import tools

mcp = FastMCP("shipsense")
POLICY = (Path(__file__).resolve().parents[2] / "policies" / "sla_compensation.md").read_text()


@mcp.tool()
def delay_summary(start: str, end: str, state: str | None = None) -> dict:
    """Late-delivery stats for orders purchased in [start, end). Dates YYYY-MM-DD. state: 2-letter code like SP."""
    return tools.delay_summary(start, end, state)


@mcp.tool()
def compensation_estimate(days_late: int, order_value: float, tier: str = "standard") -> dict:
    """Credit owed for a late order. tier is standard or premium."""
    return tools.compensation_estimate(days_late, order_value, tier)


@mcp.tool()
def get_policy() -> str:
    """The delivery SLA and compensation policy text."""
    return POLICY

@mcp.tool()
def search_policies(query: str) -> list[dict]:
    """Semantic search over delivery policy documents."""
    return tools.search_policies(query)


if __name__ == "__main__":
    mcp.run()
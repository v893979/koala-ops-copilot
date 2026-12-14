"""The inventory team's agent, published over A2A (Chapter 18).

It is deliberately a separate service with its own model, tools and owner, to
show how agents built by different teams cooperate through a protocol rather
than through shared code.

    uvicorn inventory_service.agent:a2a_app --port 8001
"""

import os

from google.adk.a2a.utils.agent_to_a2a import to_a2a
from google.adk.agents import Agent

STOCK = {
    "TENT-2P-ALP": {"name": "Alpine 2-person tent", "on_hand": 4, "restock": "2027-01-20"},
    "PACK-45L-GRY": {"name": "Trailhead 45L pack, grey", "on_hand": 0, "restock": "2027-01-08"},
    "BOOT-W-38": {"name": "Ridge hiking boot, women's 38", "on_hand": 12, "restock": None},
    "JKT-RAIN-M": {"name": "Storm rain jacket, men's M", "on_hand": 2, "restock": "2026-12-28"},
}


def check_stock(sku: str) -> dict:
    """Returns stock on hand and the next restock date for a product SKU.

    Args:
        sku: The product code, for example "TENT-2P-ALP".
    """
    item = STOCK.get(sku.strip().upper())
    if not item:
        return {"status": "not_found", "sku": sku}
    return {"status": "found", "sku": sku.upper(), **item}


inventory_agent = Agent(
    name="inventory_agent",
    model=os.environ.get("OPS_MODEL", "gemini-flash-latest"),
    description="Checks stock levels and restock dates for products by SKU.",
    instruction="Answer stock questions with check_stock. Give the number on hand "
                "and, if zero, the restock date. Do not promise delivery dates.",
    tools=[check_stock],
)

a2a_app = to_a2a(
    inventory_agent,
    host=os.environ.get("PUBLIC_HOST", "localhost"),
    port=int(os.environ.get("PORT", 8001)),
    protocol=os.environ.get("PUBLIC_PROTOCOL", "http"),
)

"""Order lookup tools (Chapters 16 and 17).

The customer's identity comes from session state, which the application sets
after the user signs in. It never comes from the model. This is the simplest
defence against the confused-deputy problem described in Chapter 7: the model
can ask about any order number it likes, but the tool only ever returns orders
that belong to the signed-in customer.
"""

from __future__ import annotations

import csv
from functools import lru_cache
from typing import Any

from google.adk.tools import ToolContext

from ..config import DATA_DIR, settings

CUSTOMER_KEY = "user:customer_id"


@lru_cache(maxsize=1)
def _load_csv() -> list[dict[str, str]]:
    with open(DATA_DIR / "orders.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _query_bigquery(customer_id: str, order_id: str | None) -> list[dict[str, Any]]:
    from google.cloud import bigquery  # imported lazily: optional dependency

    client = bigquery.Client()
    sql = f"""
        SELECT order_id, customer_id, status, item, sku, amount_aud,
               order_date, delivered_date
        FROM `{settings.bq_table}`
        WHERE customer_id = @customer_id
          AND (@order_id IS NULL OR order_id = @order_id)
        ORDER BY order_date DESC
        LIMIT 10
    """
    job = client.query(
        sql,
        job_config=bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("customer_id", "STRING", customer_id),
                bigquery.ScalarQueryParameter("order_id", "STRING", order_id),
            ]
        ),
    )
    return [dict(row.items()) for row in job.result()]


def _fetch(customer_id: str, order_id: str | None = None) -> list[dict[str, Any]]:
    if settings.orders_backend == "bigquery":
        return _query_bigquery(customer_id, order_id)
    rows = [r for r in _load_csv() if r["customer_id"] == customer_id]
    if order_id:
        rows = [r for r in rows if r["order_id"].upper() == order_id.upper()]
    return sorted(rows, key=lambda r: r["order_date"], reverse=True)[:10]


def lookup_order(order_id: str, tool_context: ToolContext) -> dict[str, Any]:
    """Looks up one order placed by the signed-in customer.

    Args:
        order_id: The order number, for example "KO-10042".

    Returns:
        A dict with "status" ("found", "not_found" or "error") and, when found,
        the order's details.
    """
    customer_id = tool_context.state.get(CUSTOMER_KEY)
    if not customer_id:
        return {"status": "error", "message": "No signed-in customer in this session."}
    rows = _fetch(customer_id, order_id.strip())
    if not rows:
        return {"status": "not_found", "order_id": order_id}
    tool_context.state["last_order_id"] = rows[0]["order_id"]
    return {"status": "found", "order": rows[0]}


def list_recent_orders(tool_context: ToolContext) -> dict[str, Any]:
    """Lists up to ten of the signed-in customer's most recent orders."""
    customer_id = tool_context.state.get(CUSTOMER_KEY)
    if not customer_id:
        return {"status": "error", "message": "No signed-in customer in this session."}
    rows = _fetch(customer_id)
    return {"status": "found", "count": len(rows), "orders": rows}

"""Tools that change things (Chapters 17 and 19).

Hard limits live here, in code. The prompt tells the model about the rules
so that it behaves well, but the code is what enforces them.
"""

from __future__ import annotations

import uuid
from typing import Any

from google.adk.tools import FunctionTool, ToolContext

from ..config import settings
from .orders import CUSTOMER_KEY, _fetch

REFUNDABLE = {"delivered", "returned"}


def issue_refund(order_id: str, amount_aud: float, reason: str,
                 tool_context: ToolContext) -> dict[str, Any]:
    """Issues a refund to the original payment method for one order.

    Args:
        order_id: The order to refund.
        amount_aud: The refund amount in Australian dollars.
        reason: A short reason, quoted from the customer where possible.
    """
    customer_id = tool_context.state.get(CUSTOMER_KEY)
    rows = _fetch(customer_id, order_id) if customer_id else []
    if not rows:
        return {"status": "rejected", "message": "Order not found for this customer."}
    order = rows[0]
    if order["status"] not in REFUNDABLE:
        return {"status": "rejected",
                "message": f"Order status is '{order['status']}', which cannot be refunded."}
    if amount_aud <= 0 or amount_aud > float(order["amount_aud"]):
        return {"status": "rejected", "message": "Amount must be positive and no more than the order total."}
    if amount_aud > settings.refund_hard_limit:
        return {"status": "escalate",
                "message": f"Refunds over AUD {settings.refund_hard_limit:.0f} need a human. Open a ticket."}
    refund_id = f"RF-{uuid.uuid4().hex[:8].upper()}"
    refunds = tool_context.state.get("refunds", [])
    tool_context.state["refunds"] = refunds + [
        {"refund_id": refund_id, "order_id": order["order_id"], "amount_aud": amount_aud, "reason": reason}
    ]
    return {"status": "issued", "refund_id": refund_id, "amount_aud": amount_aud}


def _needs_human_ok(order_id: str, amount_aud: float, reason: str) -> bool:
    """Small refunds go straight through; larger ones wait for a person."""
    return amount_aud > settings.refund_auto_limit


# FunctionTool's require_confirmation pauses the run and asks the user (or an
# approver) to confirm before the function executes (human-in-the-loop).
refund_tool = FunctionTool(issue_refund, require_confirmation=_needs_human_ok)


def create_return_label(order_id: str, tool_context: ToolContext) -> dict[str, Any]:
    """Creates a prepaid return label for a delivered order.

    Args:
        order_id: The order being returned.
    """
    customer_id = tool_context.state.get(CUSTOMER_KEY)
    rows = _fetch(customer_id, order_id) if customer_id else []
    if not rows or rows[0]["status"] != "delivered":
        return {"status": "rejected", "message": "Only delivered orders can be returned."}
    label = f"RL-{uuid.uuid4().hex[:8].upper()}"
    return {"status": "created", "label_id": label,
            "url": f"https://returns.example.com/labels/{label}.pdf"}

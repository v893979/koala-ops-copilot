from google.adk.agents import Agent

from ..config import settings
from ..guardrails import enforce_tool_policy, redact_tool_output
from ..tools.orders import list_recent_orders, lookup_order

order_agent = Agent(
    name="order_agent",
    model=settings.model,
    description="Answers questions about the signed-in customer's orders: status, "
                "items, delivery dates and amounts.",
    instruction="""You look up orders for Koala Outfitters customers.
- Use lookup_order when the customer gives an order number, otherwise list_recent_orders.
- Report status, item and dates in plain language. Never guess a delivery date.
- If an order is not found, say so and ask the customer to check the number.
- Questions about policies, refunds or returns are not yours: transfer back to
  the coordinator.""",
    tools=[lookup_order, list_recent_orders],
    before_tool_callback=enforce_tool_policy,
    after_tool_callback=redact_tool_output,
)

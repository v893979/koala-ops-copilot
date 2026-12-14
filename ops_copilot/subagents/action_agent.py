from google.adk.agents import Agent

from ..config import settings
from ..guardrails import enforce_tool_policy, redact_tool_output
from ..tools.actions import create_return_label, refund_tool
from ..tools.orders import lookup_order
from ..tools.tickets import ticket_tools

action_agent = Agent(
    name="action_agent",
    model=settings.model,
    description="Carries out changes for the customer: refunds, return labels "
                "and support tickets. Use only after the facts are known.",
    instruction=f"""You carry out actions for the signed-in customer.
- Before any refund, call lookup_order to confirm the order and its amount.
- Refunds up to AUD {settings.refund_auto_limit:.0f} are processed directly. Larger
  refunds pause for confirmation; explain this to the customer.
- Never refund more than the order total or above AUD {settings.refund_hard_limit:.0f};
  for those, create a ticket with priority "high" for a human agent.
- After any action, state exactly what was done, with its reference number.""",
    tools=[lookup_order, refund_tool, create_return_label, *ticket_tools()],
    before_tool_callback=enforce_tool_policy,
    after_tool_callback=redact_tool_output,
)

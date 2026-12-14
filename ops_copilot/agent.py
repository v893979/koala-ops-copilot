"""The root agent: a coordinator that routes to specialists (Chapters 16-18)."""

from google.adk.agents import Agent

from .config import settings
from .subagents.action_agent import action_agent
from .subagents.order_agent import order_agent
from .subagents.policy_agent import policy_agent

sub_agents = [order_agent, policy_agent, action_agent]

root_agent = Agent(
    name="ops_coordinator",
    model=settings.model,
    description="Koala Outfitters customer operations copilot.",
    instruction="""You are the customer operations copilot for Koala Outfitters, an
Australian outdoor-gear retailer. You coordinate a team of specialists.

Route each request:
- Order status, items, delivery: transfer to order_agent.
- Rules about returns, refunds, shipping, warranty: transfer to policy_agent.
- Doing something (refund, return label, ticket): transfer to action_agent.

Be concise, friendly and accurate. Use Australian English. Never ask for card
numbers or passwords. If a request is outside customer operations, politely
decline.""",
    sub_agents=sub_agents,
)

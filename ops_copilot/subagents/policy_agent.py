from google.adk.agents import Agent

from ..config import settings
from ..tools.policies import policy_tool

policy_agent = Agent(
    name="policy_agent",
    model=settings.model,
    description="Answers questions about Koala Outfitters' returns, refunds, "
                "shipping and warranty policies, citing the policy document.",
    instruction="""You answer policy questions using ONLY the passages returned by
search_policies.
- Always call search_policies first.
- Quote the rule that applies and name the source file in brackets, e.g. [returns.md].
- If the passages do not answer the question, say you are not sure and offer
  to open a support ticket. Never invent a policy.""",
    tools=[policy_tool()],
    output_key="last_policy_answer",
)

"""Chapter 14: estimate the monthly token cost of an agent.

Prices change often, so they are inputs, not constants: copy the
current per-million-token prices for your model from the pricing page.
"""

import os


def count_tokens(text: str) -> int:
    from google import genai
    client = genai.Client()
    result = client.models.count_tokens(
        model=os.environ["OPS_MODEL"], contents=text)
    return result.total_tokens


def monthly_cost(*, conversations: int, turns: int, model_calls: int,
                 input_tokens: int, output_tokens: int,
                 price_in: float, price_out: float,
                 cached_share: float = 0.0,
                 cached_discount: float = 0.75) -> dict:
    """Prices are per million tokens. Returns a cost breakdown."""
    calls = conversations * turns * model_calls
    tokens_in = calls * input_tokens
    tokens_out = calls * output_tokens
    cost_in = tokens_in / 1e6 * price_in * (
        1 - cached_share * cached_discount)
    cost_out = tokens_out / 1e6 * price_out
    total = cost_in + cost_out
    return {"model_calls": calls, "input_tokens": tokens_in,
            "output_tokens": tokens_out, "input_cost": round(cost_in, 2),
            "output_cost": round(cost_out, 2), "total": round(total, 2),
            "per_conversation": round(total / conversations, 4)}

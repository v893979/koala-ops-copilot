"""Chapter 3: a minimal ReAct loop, written without a framework."""

import json

TOOLS = {
    "order_status": lambda order_id: {"KO-10041": "delivered"}.get(
        order_id, "unknown order"),
    "days_since_delivery": lambda order_id: 12,
}

PROMPT = """You are a support agent. Tools: {tools}.
Reply with JSON: {{"thought": ..., "tool": ..., "args": {{...}}}}
or, when you can answer, {{"thought": ..., "answer": ...}}.
Question: {question}
Steps so far: {steps}"""


def react(question: str, model, max_steps: int = 5) -> str:
    steps = []
    for _ in range(max_steps):           # hard limit: no endless loops
        prompt = PROMPT.format(tools=list(TOOLS), question=question,
                               steps=json.dumps(steps))
        move = model(prompt)                       # reason
        if "answer" in move:
            return move["answer"]
        tool = TOOLS.get(move.get("tool"))
        if tool is None:                           # unknown tool
            result = f"error: no tool {move.get('tool')!r}"
        else:
            result = tool(**move.get("args", {}))  # act
        steps.append({"thought": move.get("thought"),
                      "tool": move.get("tool"),
                      "observation": result})      # observe
    return "Sorry, I could not finish. A person will follow up."


if __name__ == "__main__":
    from _model import gemini_json
    print(react("Can I still return order KO-10041?", gemini_json))

"""Chapter 8: the routing pattern in LangGraph, for comparison."""

from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict, total=False):
    question: str
    route: str
    answer: str


def classify(state: State) -> State:
    refund = "refund" in state["question"].lower()
    return {"route": "billing" if refund else "general"}


def billing(state: State) -> State:
    return {"answer": "Routing you to the refunds workflow."}


def general(state: State) -> State:
    return {"answer": "Here is what I found in our help centre."}


graph = StateGraph(State)
graph.add_node("classify", classify)
graph.add_node("billing", billing)
graph.add_node("general", general)
graph.add_edge(START, "classify")
graph.add_conditional_edges("classify", lambda s: s["route"],
                            {"billing": "billing", "general": "general"})
graph.add_edge("billing", END)
graph.add_edge("general", END)
app = graph.compile()

if __name__ == "__main__":
    print(app.invoke({"question": "I want a refund for KO-10041"}))

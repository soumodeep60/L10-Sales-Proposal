"""Day 5-style supervisor with three least-privilege proposal specialists."""
from typing import TypedDict
from langgraph.graph import END, START, StateGraph


class SpecialistState(TypedDict, total=False):
    question: str
    route: str
    turns: int
    token_budget: int
    steps: list
    answer: str


AGENT_PERMISSIONS = {
    "Supervisor": {"route"},
    "Retriever": {"search_past_wins", "get_rate_card"},
    "Analyst": {"build_quote"},
    "Actioner": {"send_proposal"},
}


def supervisor(state: SpecialistState) -> dict:
    question = state["question"].lower()
    route = "retriever"
    if any(word in question for word in ("quote", "price", "cost", "discount", "margin")):
        route = "analyst"
    if any(word in question for word in ("send", "send_proposal", "publish")):
        route = "actioner"
    return {"route": route, "turns": 1,
            "steps": [{"agent": "Supervisor", "action": f"Routed to {route} specialist"}]}


def retriever(state: SpecialistState) -> dict:
    return {"turns": state["turns"] + 1,
            "steps": state["steps"] + [{"agent": "Retriever",
                    "action": "Searched comparable past wins and retrieved the validated rate card"}]}


def analyst(state: SpecialistState) -> dict:
    return {"turns": state["turns"] + 1,
            "steps": state["steps"] + [{"agent": "Analyst",
                    "action": "Built quote and evaluated discount and margin guardrails"}]}


def actioner(state: SpecialistState) -> dict:
    return {"turns": state["turns"] + 1,
            "steps": state["steps"] + [{"agent": "Actioner",
                    "action": "Prepared send_proposal as a manager-only action"}]}


def route_to_specialist(state: SpecialistState) -> str:
    return state["route"]


def build_supervisor_graph():
    graph = StateGraph(SpecialistState)
    graph.add_node("Supervisor", supervisor)
    graph.add_node("Retriever", retriever)
    graph.add_node("Analyst", analyst)
    graph.add_node("Actioner", actioner)
    graph.add_edge(START, "Supervisor")
    graph.add_conditional_edges(
        "Supervisor",
        route_to_specialist,
        {"retriever": "Retriever", "analyst": "Analyst", "actioner": "Actioner"},
    )
    graph.add_edge("Retriever", END)
    graph.add_edge("Analyst", END)
    graph.add_edge("Actioner", END)
    return graph.compile()


def run_specialists(question: str) -> dict:
    initial = {"question": question, "turns": 0, "token_budget": 20000, "steps": []}
    final = build_supervisor_graph().invoke(initial)
    return {
        "route": final["route"],
        "turns": final["turns"],
        "steps": [
            {
                "name": step["agent"],
                "tokens": 0,
                "cost_usd": 0,
                "latency_ms": 0,
                "models": [],
                "tool_calls": [],
                "tool_results": [],
                "output": step["action"],
            }
            for step in final["steps"]
        ],
    }

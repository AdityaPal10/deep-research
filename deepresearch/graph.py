from __future__ import annotations

from langgraph.graph import StateGraph, END

from .agents.critic import critic_node
from .agents.researcher import researcher_node
from .agents.supervisor import supervisor_node
from .agents.writer import writer_node
from .state import ResearchState


def build_graph():
    g = StateGraph(ResearchState)

    g.add_node("supervisor", supervisor_node)
    g.add_node("researcher", researcher_node)
    g.add_node("critic", critic_node)
    g.add_node("writer", writer_node)

    g.set_entry_point("supervisor")
    g.add_edge("supervisor", "researcher")
    g.add_edge("researcher", "critic")
    g.add_conditional_edges(
        "critic",
        _route_after_critic,
        {"researcher": "researcher", "writer": "writer"},
    )
    g.add_edge("writer", END)
    return g.compile()


def _route_after_critic(state: ResearchState) -> str:
    verdict = state.get("critic_verdict")
    if verdict is None or verdict.ready:
        return "writer"
    return "researcher"

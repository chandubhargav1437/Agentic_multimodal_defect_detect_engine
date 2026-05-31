"""
backend/app/agents/graph.py
────────────────────────────
LangGraph state machine definition.

Graph topology:
  START
    └─► image_analyzer
          └─► query_enhancer
                └─► retriever
                      └─► decision ──[generate]──► solution_generator ──► END
                                   └─[clarify]──► clarification ──► awaiting_clarification
                                                   (loop back via resume_after_clarification)

The clarification loop uses a special "awaiting_clarification" pseudo-end
so the Gradio UI can pause, collect the user's answer, then call
`resume_graph(state, clarification_answer=...)` to continue.
"""

from __future__ import annotations

from langgraph.graph import StateGraph, END

from app.agents.state import AgentState
from app.agents.nodes import (
    image_analyzer_node,
    query_enhancer_node,
    retriever_node,
    decision_node,
    clarification_node,
    solution_generator_node,
)


# ── Routing function ──────────────────────────────────────────────────────────

def _route_decision(state: AgentState) -> str:
    """
    Conditional edge after the decision node.
    Returns the next node name based on state['next_action'].
    """
    action = state.get("next_action", "generate")
    if action == "clarify":
        return "clarification"
    if action == "error":
        return END
    return "solution_generator"


def _route_image_analyzer(state: AgentState) -> str:
    """Check for hard errors from vision node."""
    if state.get("next_action") == "error":
        return END
    return "query_enhancer"


# ── Graph builder ─────────────────────────────────────────────────────────────

def build_graph() -> StateGraph:
    """
    Construct and compile the LangGraph state machine.

    Returns a compiled graph that can be invoked with:
        graph.invoke(initial_state)
    """
    builder = StateGraph(AgentState)

    # ── Register nodes ─────────────────────────────────────────────────────
    builder.add_node("image_analyzer", image_analyzer_node)
    builder.add_node("query_enhancer", query_enhancer_node)
    builder.add_node("retriever", retriever_node)
    builder.add_node("decision", decision_node)
    builder.add_node("clarification", clarification_node)
    builder.add_node("solution_generator", solution_generator_node)

    # ── Entry point ────────────────────────────────────────────────────────
    builder.set_entry_point("image_analyzer")

    # ── Edges ──────────────────────────────────────────────────────────────
    # After image analyzer: either continue or end on hard error
    builder.add_conditional_edges(
        "image_analyzer",
        _route_image_analyzer,
        {
            "query_enhancer": "query_enhancer",
            END: END,
        },
    )

    builder.add_edge("query_enhancer", "retriever")
    builder.add_edge("retriever", "decision")

    # Decision: generate or clarify
    builder.add_conditional_edges(
        "decision",
        _route_decision,
        {
            "solution_generator": "solution_generator",
            "clarification": "clarification",
            END: END,
        },
    )

    # After clarification the graph pauses (returns to caller).
    # The UI injects the user's answer and calls the graph again from
    # query_enhancer (with the updated state).
    builder.add_edge("clarification", END)

    builder.add_edge("solution_generator", END)

    return builder.compile()


# ── Singleton compiled graph ──────────────────────────────────────────────────
_compiled_graph = None


def get_graph():
    """Return the singleton compiled graph."""
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = build_graph()
    return _compiled_graph


def run_graph(initial_state: AgentState) -> AgentState:
    """
    Invoke the full graph from the beginning.

    Args:
        initial_state: Must include at least 'image_bytes' and 'user_query'.

    Returns:
        Final AgentState after graph execution.
    """
    graph = get_graph()
    result = graph.invoke(dict(initial_state))
    return result


def resume_graph(state: AgentState, clarification_answer: str) -> AgentState:
    """
    Resume the pipeline after the user answered the clarification question.
    Re-enters at query_enhancer with the updated state.

    Args:
        state: State from the first run (paused at clarification).
        clarification_answer: User's text answer to the clarification question.

    Returns:
        Final AgentState.
    """
    updated_state = dict(state)
    updated_state["clarification_answer"] = clarification_answer
    updated_state["next_action"] = "enhance_query"

    # Re-run from query_enhancer
    graph = get_graph()

    # We manually sequence remaining nodes; simplest approach for hackathon:
    # re-invoke the full graph (image_analyzer is idempotent since image_bytes unchanged)
    result = graph.invoke(updated_state)
    return result

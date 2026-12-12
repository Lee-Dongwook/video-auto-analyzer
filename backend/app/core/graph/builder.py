from typing import Any

from app.core.agents.registry import create_agent_registry
from app.core.graph.nodes.chat_input import chat_input_node
from app.core.graph.nodes.chat_response import (
    create_chat_response_node,
)
from app.core.state import AgentName, GraphState
from app.core.supervisor import Supervisor
from app.domains.chat.providers.base import ChatProvider
from langgraph.graph import END, START, StateGraph


def route_after_supervisor(state: GraphState) -> str:
    if state.get("task_status") in {
        "waiting_for_input",
        "waiting_for_approval",
        "failed",
        "completed",
    }:
        return "finish"

    next_agent = state.get("next_agent")
    return next_agent or "finish"

def finalize_execution(state: GraphState) -> dict:
    if state.get("task_status") in {
        "failed",
        "waiting_for_input",
        "waiting_for_approval",
    }:
        return {}

    return {"task_status": "completed"}

def build_graph(
    supervisor: Supervisor | None = None,
    agent_registry: dict[AgentName, Any] | None = None,
    checkpointer: Any | None = None,
    chat_provider: ChatProvider | None = None,
):
    if agent_registry is None:
        agent_registry = create_agent_registry()
    
    available_agents = set(agent_registry.keys())

    if supervisor is None:
        supervisor = Supervisor(
            available_agents=available_agents,
        )
    else:
        supervisor.set_available_agents(available_agents)

    graph = StateGraph(GraphState)

    graph.add_node("chat_input", chat_input_node)
    graph.add_node("chat_response", create_chat_response_node(chat_provider))
    graph.add_node("supervisor", supervisor.analyze_request_node)
    # Re-entering "supervisor" would re-plan and reset every step to pending.
    graph.add_node("evaluate", supervisor.evaluate_execution_node)

    for agent_name, agent_node in agent_registry.items():
        graph.add_node(agent_name, agent_node)

    graph.add_node("finalize", finalize_execution)

    graph.add_edge(START, "chat_input")
    graph.add_edge("chat_input", "supervisor")

    destinations = {
        agent_name: agent_name
        for agent_name in agent_registry
    }
    destinations["finish"] = "finalize"

    for node in ("supervisor", "evaluate"):
        graph.add_conditional_edges(node, route_after_supervisor, destinations)

    for agent_name in agent_registry:
        graph.add_edge(agent_name, "evaluate")

    graph.add_edge("finalize", "chat_response")
    graph.add_edge("chat_response", END)

    return graph.compile(checkpointer=checkpointer)

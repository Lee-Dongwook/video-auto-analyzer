from typing import Any

from langgraph.graph import END, START, StateGraph

from app.core.agents.registry import create_agent_registry
from app.core.graph.router import route_to_next_agent
from app.core.state import AgentName, GraphState
from app.core.supervisor import Supervisor


def route_after_supervisor(state: GraphState) -> str:
    if state.get("task_status") in {
        "waiting_for_input",
        "waiting_for_approval",
    }:
        return "end"

    return route_to_next_agent(state) or "finish"


def route_after_agent(state: GraphState) -> str:
    if state.get("task_status") == "failed":
        return "finish"

    return route_to_next_agent(state) or "finish"


def finalize_execution(state: GraphState) -> dict:
    if state.get("task_status") == "failed":
        return {}

    return {"task_status": "completed"}


def build_graph(
    supervisor: Supervisor | None = None,
    agent_registry: dict[AgentName, Any] | None = None,
    checkpointer: Any | None = None,
):
    supervisor = supervisor or Supervisor()

    if agent_registry is None:
        agent_registry = create_agent_registry()

    graph = StateGraph(GraphState)

    graph.add_node("supervisor", supervisor.analyze_request_node)

    for agent_name, agent_node in agent_registry.items():
        graph.add_node(agent_name, agent_node)

    graph.add_node("finalize", finalize_execution)

    graph.add_edge(START, "supervisor")

    destinations = {
        agent_name: agent_name
        for agent_name in agent_registry
    }
    destinations["finish"] = "finalize"

    graph.add_conditional_edges(
        "supervisor",
        route_after_supervisor,
        {
            **destinations,
            "end": END,
        },
    )

    for agent_name in agent_registry:
        graph.add_conditional_edges(
            agent_name,
            route_after_agent,
            destinations,
        )

    graph.add_edge("finalize", END)

    return graph.compile(checkpointer=checkpointer)

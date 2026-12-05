from langgraph.graph import END, START, StateGraph

from app.core.state import GraphState
from app.core.supervisor import Supervisor

def build_graph(
    supervisor: Supervisor | None = None,
):
    supervisor = supervisor or Supervisor()

    graph = StateGraph(GraphState)

    graph.add_node(
        "supervisor",
        supervisor.analyze_request_node,
    )

    graph.add_edge(START, "supervisor")

    graph.add_conditional_edges(
        "supervisor",
        route_after_supervisor,
        {
            "waiting_for_input": END,
            "waiting_for_approval": END,
            "continue": END,
        },
    )

    return graph.compile()

def route_after_supervisor(state: GraphState) -> str:
    if state.get("task_status") == "waiting_for_input":
        return "waiting_for_input"

    if state.get("task_status") == "waiting_for_approval":
        return "waiting_for_approval"

    return "continue"

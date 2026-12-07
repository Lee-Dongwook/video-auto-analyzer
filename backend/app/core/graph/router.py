from app.core.graph.dependencies import resolve_next_agent
from app.core.state import AgentName, GraphState


def route_to_next_agent(state: GraphState) -> AgentName | None:
    """
    Find the next pending agent in the execution plan.
    """
    execution_plan = state.get("execution_plan", [])
    return resolve_next_agent(execution_plan)

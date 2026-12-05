from app.core.state import GraphState, AgentName

def route_to_next_agent(state: GraphState) -> AgentName:
    """
    Find the next pending agent in the execution plan.
    """

    execution_plan = state.get("execution_plan", [])

    for step in execution_plan:
        if step["status"] == "pending":
            return step["agent"]
    
    return None

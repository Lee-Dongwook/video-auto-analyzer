from typing import Any

from app.core.state import AgentName, GraphState
from app.core.schemas import AgentExecutionResult

def create_agent_node(agent_name: AgentName):
    async def agent_node(state: GraphState) -> dict[str, Any]:
        execution_plan = [
            dict(step) for step in state.get("execution_plan",[])
        ]

        for step in execution_plan:
            if (
                step["agent"] == agent_name
                and step["status"] == "pending"
            ):
                step["status"] = "completed"
                break
        
        result = AgentExecutionResult(
            agent=agent_name,
            status="completed",
            output_refs=[],
        )
            
        return {
            "current_agent": agent_name,
            "execution_plan": execution_plan,
            "agent_results": [
                *state.get("agent_results",[]),
                result.model_dump(),
            ],
        }
    
    return agent_node

AGENT_REGISTRY = {
    "video_analysis": create_agent_node("video_analysis"),
    "video_editing": create_agent_node("video_editing"),
    "content": create_agent_node("content"),
    "publishing": create_agent_node("publishing"),
}

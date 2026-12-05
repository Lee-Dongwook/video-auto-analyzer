
from typing import Any

from app.core.agents.base import BaseAgent
from app.core.schemas import AgentExecutionResult
from app.core.state import AgentName, GraphState


class PlaceholderAgent(BaseAgent):
    """Temporary agent implementation."""

    async def execute(self, state: GraphState) -> list[str]:
        # TODO: Connect actual agent services.
        return []


def create_agent_node(agent: BaseAgent):
    async def agent_node(state: GraphState) -> dict[str, Any]:
        execution_plan = [
            dict(step) for step in state.get("execution_plan", [])
        ]
        agent_results = list(state.get("agent_results", []))

        try:
            output_refs = await agent.execute(state)

            status = "completed"
            error = None

        except Exception as exc:
            output_refs = []
            status = "failed"
            error = str(exc)

        for step in execution_plan:
            if (
                step["agent"] == agent.name
                and step["status"] == "pending"
            ):
                step["status"] = status
                break

        result = AgentExecutionResult(
            agent=agent.name,
            status=status,
            output_refs=output_refs,
            error=error,
        )

        agent_results.append(result.model_dump())

        return {
            "current_agent": agent.name,
            "execution_plan": execution_plan,
            "agent_results": agent_results,
            "task_status": (
                "failed" if status == "failed" else "running"
            ),
        }

    return agent_node


def create_agent_registry() -> dict[AgentName, Any]:
    agents: list[BaseAgent] = [
        PlaceholderAgent("video_analysis"),
        PlaceholderAgent("video_editing"),
        PlaceholderAgent("content"),
        PlaceholderAgent("publishing"),
    ]

    return {
        agent.name: create_agent_node(agent)
        for agent in agents
    }


AGENT_REGISTRY = create_agent_registry()

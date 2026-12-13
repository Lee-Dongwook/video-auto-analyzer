import logging
from datetime import datetime, timezone
from time import perf_counter
from typing import Any, Callable

from app.core.agents.base import BaseAgent
from app.core.agents.retry import execute_with_retry
from app.core.agents.video_analysis import VideoAnalysisAgent
from app.core.agents.video_editing import VideoEditingAgent
from app.core.schemas import AgentExecutionResult
from app.core.state import AgentName, GraphState
from app.core.tools.context import ToolContext
from app.core.tools.permissions import AGENT_TOOL_PERMISSIONS
from app.core.tools.registry import ToolRegistry
from app.domains.video.tools import (
    GetVideoAudioAnalysisTool,
    GetVideoMetadataTool,
    GetVideoScenesTool,
    GetVideoVisualAnalysisTool,
)

logger = logging.getLogger(__name__)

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

        current_step = next(
            (
               step for step in execution_plan
               if step["agent"] == agent.name
               and step["status"] == "pending" 
            ),
            None,
        )

        if current_step is None:
            raise RuntimeError(
                f"No pending execution step for agent: {agent.name}"
            )

        dependencies = current_step.get("depends_on", [])

        input_refs = [
            ref
            for result in agent_results
            if (
                result["status"] == "completed"
                and result["agent"] in dependencies
            )
            for ref in result["output_refs"]
        ]

        agent_state: GraphState = {
            **state,
            "current_agent": agent.name,
            "input_refs": input_refs,
        }

        started_at = datetime.now(timezone.utc)
        start_time = perf_counter()

        logger.info(
            "Agent execution started | agent=%s",
            agent.name,
        )

        try:
            output_refs = await execute_with_retry(
                operation=lambda: agent.execute(agent_state),
                agent_name=agent.name,
            )
            status = "completed"
            error = None
            error_type = None

            logger.info(
                "Agent execution completed | agent=%s output_count=%d",
                agent.name,
                len(output_refs),
            )

        except Exception as exc:
            output_refs = []
            status = "failed"
            error = str(exc)
            error_type = type(exc).__name__

            logger.exception(
                "Agent execution failed | agent=%s error_type=%s",
                agent.name,
                error_type,
            )
        
        completed_at = datetime.now(timezone.utc)
        duration_ms = (perf_counter() - start_time) * 1000

        logger.info(
            "Agent execution finished | agent=%s status=%s duration_ms=%.2f",
            agent.name,
            status,
            duration_ms,
        )

        for step in execution_plan:
            if (
                step["agent"] == agent.name
                and step["status"] == "pending"
            ):
                step["status"] = status
                step["input_refs"] = input_refs
                step["output_refs"] = output_refs
                break

        result = AgentExecutionResult(
            agent=agent.name,
            status=status,
            output_refs=output_refs,
            error=error,
            error_type=error_type,
            started_at=started_at,
            completed_at=completed_at,
            duration_ms=duration_ms,
        )

        agent_results.append(result.model_dump())

        result_update = {
            "current_agent": agent.name,
            "input_refs": input_refs,
            "execution_plan": execution_plan,
            "agent_results": agent_results,
            "task_status": (
                "failed" if status == "failed" else "running"
            )
        }
        if status == "completed":
            if "editing_plan" in agent_state:
                result_update["editing_plan"] = agent_state["editing_plan"]

            if "timeline_id" in agent_state:
                result_update["timeline_id"] = agent_state["timeline_id"]

        return result_update

    return agent_node


def create_agent_registry(
    tool_registry: ToolRegistry | None = None,
    additional_agents: list[BaseAgent] | None = None,
)-> dict[AgentName, Callable]:

    if tool_registry is None:
        tool_registry = ToolRegistry()
    
    if "get_video_metadata" not in tool_registry:
        tool_registry.register(GetVideoMetadataTool())

    if "get_video_scenes" not in tool_registry:
        tool_registry.register(GetVideoScenesTool())
    
    if "get_video_visual_analysis" not in tool_registry:
        tool_registry.register(GetVideoVisualAnalysisTool())
    
    if "get_video_audio_analysis" not in tool_registry:
        tool_registry.register(GetVideoAudioAnalysisTool())
    
    analysis_context = ToolContext(
        registry=tool_registry,
        allowed_tools=AGENT_TOOL_PERMISSIONS.get(
            "video_analysis", []
        ),
    )

    editing_context = ToolContext(
        registry=tool_registry,
        allowed_tools=AGENT_TOOL_PERMISSIONS.get(
            "video_editing", []
        ),
    )

    agents: list[BaseAgent] = [
        VideoAnalysisAgent(
            tool_context=analysis_context,
        ),
        VideoEditingAgent(
            tool_context=editing_context
        ),
        PlaceholderAgent(
            name="content",
        ),
        PlaceholderAgent(
            name="publishing",
        ),
    ]
    
    if additional_agents:
        agents.extend(additional_agents)
    
    agent_registry: dict[AgentName, Callable] = {}

    for agent in agents:
        if agent.name in agent_registry:
            raise ValueError(
                f"Duplicate agent registration: {agent.name}"
            )
        
        agent_registry[agent.name] = create_agent_node(agent)

    return agent_registry

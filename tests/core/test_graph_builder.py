
import pytest

from app.core.graph.builder import build_graph
from app.core.supervisor import Supervisor
from app.core.schemas import SupervisorDecision
from app.core.agents.base import BaseAgent
from app.core.state import GraphState
from app.core.agents.registry import create_agent_node

class FakeSuccessAgent(BaseAgent):
    async def execute(self, state: GraphState) -> list[str]:
        return ["scene-001"]


class FakeFailureAgent(BaseAgent):
    async def execute(self, state: GraphState) -> list[str]:
        raise RuntimeError("Video analysis failed")

class FakeDecisionProvider:
    async def analyze(self, **kwargs):
        return SupervisorDecision(
            intent="analyze_video",
            requirements={},
            execution_plan=[
                {
                    "agent": "video_analysis",
                    "action": "Analyze source video",
                }
            ],
            requires_approval=False,
            clarification_needed=False,
            clarification_question=None,
        )


@pytest.mark.asyncio
async def test_graph_executes_supervisor():
    supervisor = Supervisor(
        decision_provider=FakeDecisionProvider()
    )

    graph = build_graph(supervisor)

    result = await graph.ainvoke(
        {
            "user_request": "Analyze my video",
            "source_video_ids": ["video-001"],
        }
    )

    # Supervisor decision
    assert result["intent"] == "analyze_video"

    # Execution plan
    assert len(result["execution_plan"]) == 1
    assert result["execution_plan"][0]["agent"] == "video_analysis"
    assert result["execution_plan"][0]["action"] == "Analyze source video"


@pytest.mark.asyncio
async def test_graph_executes_agents_in_order():
    supervisor = Supervisor(
        decision_provider=FakeDecisionProvider()
    )

    graph = build_graph(supervisor)

    result = await graph.ainvoke(
        {
            "user_request": "Analyze my video",
            "source_video_ids": ["video-001"],
        },
        config={"recursion_limit": 30},
    )

    # Graph execution
    assert result["task_status"] == "completed"

    # Agent execution
    assert result["current_agent"] == "video_analysis"

    # Execution plan
    assert len(result["execution_plan"]) == 1
    assert result["execution_plan"][0]["status"] == "completed"

    # Agent execution results
    assert len(result["agent_results"]) == 1
    assert result["agent_results"][0]["agent"] == "video_analysis"
    assert result["agent_results"][0]["status"] == "completed"
    assert result["agent_results"][0]["output_refs"] == []
    assert result["agent_results"][0]["error"] is None

@pytest.mark.asyncio
async def test_graph_executes_injected_agent():
    supervisor = Supervisor(
        decision_provider=FakeDecisionProvider()
    )

    agent = FakeSuccessAgent("video_analysis")

    graph = build_graph(
        supervisor=supervisor,
        agent_registry={
            "video_analysis": create_agent_node(agent)
        },
    )

    result = await graph.ainvoke(
        {
            "user_request": "Analyze my video",
            "source_video_ids": ["video-001"],
        }
    )

    assert result["task_status"] == "completed"
    assert result["agent_results"][0]["status"] == "completed"
    assert result["agent_results"][0]["output_refs"] == ["scene-001"]

@pytest.mark.asyncio
async def test_graph_handles_agent_failure():
    supervisor = Supervisor(
        decision_provider=FakeDecisionProvider()
    )

    agent = FakeFailureAgent("video_analysis")

    graph = build_graph(
        supervisor=supervisor,
        agent_registry={
            "video_analysis": create_agent_node(agent)
        },
    )

    result = await graph.ainvoke(
        {
            "user_request": "Analyze my video",
            "source_video_ids": ["video-001"],
        }
    )

    assert result["task_status"] == "failed"
    assert result["agent_results"][0]["status"] == "failed"
    assert result["agent_results"][0]["error"] == "Video analysis failed"
    assert result["execution_plan"][0]["status"] == "failed"


import pytest
from app.core.agents.base import BaseAgent
from app.core.agents.registry import create_agent_node
from app.core.graph.builder import build_graph
from app.core.schemas import SupervisorDecision
from app.core.state import GraphState
from app.core.supervisor import Supervisor


class FakeSuccessAgent(BaseAgent):
    async def execute(self, state: GraphState) -> list[str]:
        return ["scene-001"]


class FakeFailureAgent(BaseAgent):
    async def execute(self, state: GraphState) -> list[str]:
        raise RuntimeError("Video analysis failed")


class FakeEditingAgent(BaseAgent):
    async def execute(self, state: GraphState) -> list[str]:
        input_refs = state.get("input_refs", [])

        assert input_refs == ["scene-001"]

        return ["timeline-001"]

class FakeChatProvider:
    async def generate_response(self, **kwargs) -> str:
        return "done"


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

class FakeTwoStepDecisionProvider:
    async def analyze(self, **kwargs):
        return SupervisorDecision(
            intent="full_workflow",
            requirements={},
            execution_plan=[
                {
                    "agent": "video_analysis",
                    "action": "Analyze source video",
                },
                {
                    "agent": "video_editing",
                    "action": "Create editing timeline",
                    "depends_on": ["video_analysis"],
                },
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

    graph = build_graph(supervisor, chat_provider=FakeChatProvider())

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

    agent = FakeSuccessAgent("video_analysis")

    graph = build_graph(
        supervisor=supervisor,
        chat_provider=FakeChatProvider(),
        agent_registry={
            "video_analysis": create_agent_node(agent)
        },
    )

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
    assert result["agent_results"][0]["output_refs"] == ["scene-001"]
    assert result["agent_results"][0]["error"] is None

@pytest.mark.asyncio
async def test_graph_executes_injected_agent():
    supervisor = Supervisor(
        decision_provider=FakeDecisionProvider()
    )

    agent = FakeSuccessAgent("video_analysis")

    graph = build_graph(
        supervisor=supervisor,
        chat_provider=FakeChatProvider(),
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
        chat_provider=FakeChatProvider(),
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

@pytest.mark.asyncio
async def test_graph_passes_agent_outputs_to_next_agent():
    supervisor = Supervisor(
        decision_provider=FakeTwoStepDecisionProvider()
    )

    analysis_agent = FakeSuccessAgent("video_analysis")
    editing_agent = FakeEditingAgent("video_editing")

    agent_registry = {
        "video_analysis": create_agent_node(analysis_agent),
        "video_editing": create_agent_node(editing_agent),
    }

    graph = build_graph(
        supervisor=supervisor,
        chat_provider=FakeChatProvider(),
        agent_registry=agent_registry,
    )

    result = await graph.ainvoke(
        {
            "user_request": "Analyze and edit my video",
            "source_video_ids": ["video-001"],
        }
    )

    assert result["task_status"] == "completed"

    assert len(result["agent_results"]) == 2

    assert result["agent_results"][0]["output_refs"] == [
        "scene-001"
    ]

    assert result["agent_results"][1]["output_refs"] == [
        "timeline-001"
    ]

    assert result["execution_plan"][0]["input_refs"] == []
    assert result["execution_plan"][0]["output_refs"] == [
        "scene-001"
    ]

    assert result["execution_plan"][1]["input_refs"] == [
        "scene-001"
    ]
    assert result["execution_plan"][1]["output_refs"] == [
        "timeline-001"
    ]

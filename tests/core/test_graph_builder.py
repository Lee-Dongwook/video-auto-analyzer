import pytest

from app.core.graph.builder import build_graph
from app.core.supervisor import Supervisor
from app.core.schemas import SupervisorDecision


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

    assert result["intent"] == "analyze_video"
    assert result["task_status"] == "planning"
    assert len(result["execution_plan"]) == 1

@pytest.mark.asyncio
async def test_graph_executes_agents_in_order():
    supervisor = Supervisor(
        decision_provider=FakeDecisionProvider()
    )

    graph = build_graph(supervisor)

    async for event in graph.astream(
        {
            "user_request": "Analyze my video",
            "source_video_ids": ["video-001"],
        },
        config={
            "recursion_limit": 20,
        },
        stream_mode="updates",
    ):
        print("\nGRAPH EVENT:")
        print(event)

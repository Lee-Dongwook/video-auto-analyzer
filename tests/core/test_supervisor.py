import pytest

from app.core.schemas import SupervisorDecision
from app.core.supervisor import Supervisor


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
async def test_supervisor_creates_execution_plan():
    supervisor = Supervisor(
        decision_provider=FakeDecisionProvider()
    )

    result = await supervisor.analyze_request_node(
        {
            "user_request": "Analyze my video",
            "source_video_ids": ["video-001"],
        }
    )

    assert result["intent"] == "analyze_video"
    assert result["task_status"] == "planning"
    assert result["execution_plan"][0]["agent"] == "video_analysis"
    assert result["execution_plan"][0]["status"] == "pending"

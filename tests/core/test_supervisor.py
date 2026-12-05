import pytest

from app.core.state import GraphState
from app.core.supervisor import Supervisor


@pytest.mark.integration
@pytest.mark.asyncio
async def test_analyze_video_editing_request():
    supervisor = Supervisor()

    state: GraphState = {
        "user_request": "이 영상에서 재밌는 장면만 골라서 30초 쇼츠로 만들어줘.",
        "source_video_ids": ["video-001"],
        "project_id": "project-001",
        "analysis_results": {},
    }

    result = await supervisor.analyze_request(state)

    assert result.intent == "create_edit"
    assert len(result.execution_plan) > 0

    agents = [step.agent for step in result.execution_plan]

    assert "video_editing" in agents

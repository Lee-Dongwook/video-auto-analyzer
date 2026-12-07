
from unittest.mock import AsyncMock

import pytest

from app.core.agents.base import BaseAgent
from app.core.state import AgentName
from app.core.tools.base import ToolResult
from app.core.tools.context import ToolContext


class DummyAgent(BaseAgent):
    async def execute(self, state):
        return []


@pytest.mark.asyncio
async def test_execute_tool():
    expected = ToolResult(
        success=True,
        data={"duration_seconds": 120},
    )

    tool_context = AsyncMock(spec=ToolContext)
    tool_context.execute.return_value = expected

    agent = DummyAgent(
        name="video_analysis",
        tool_context=tool_context,
    )

    result = await agent.execute_tool(
        "get_video_metadata",
        {"video_id": "test-video-id"},
    )

    assert result.success is True
    assert result.data == {"duration_seconds": 120}

    tool_context.execute.assert_awaited_once_with(
        "get_video_metadata",
        {"video_id": "test-video-id"},
    )


@pytest.mark.asyncio
async def test_execute_tool_without_context():
    agent = DummyAgent(name="video_analysis")

    with pytest.raises(RuntimeError, match="ToolContext is not configured"):
        await agent.execute_tool(
            "get_video_metadata",
            {"video_id": "test-video-id"},
        )

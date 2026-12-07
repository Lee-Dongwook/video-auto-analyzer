
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.core.agents.video_analysis import VideoAnalysisAgent
from app.core.tools.base import ToolResult
from app.core.tools.context import ToolContext


@pytest.mark.asyncio
async def test_get_video_metadata():
    expected = {"video_id": "test-id", "duration_seconds": 120}

    tool_context = AsyncMock(spec=ToolContext)
    tool_context.execute.return_value = ToolResult(
        success=True,
        data=expected,
    )

    agent = VideoAnalysisAgent(
        video_service=MagicMock(),
        tool_context=tool_context,
    )

    result = await agent.get_video_metadata("test-id")

    assert result == expected
    tool_context.execute.assert_awaited_once_with(
        "get_video_metadata",
        {"video_id": "test-id"},
    )


@pytest.mark.asyncio
async def test_get_video_scenes():
    expected = {"video_id": "test-id", "scene_count": 2, "scenes": []}

    tool_context = AsyncMock(spec=ToolContext)
    tool_context.execute.return_value = ToolResult(
        success=True,
        data=expected,
    )

    agent = VideoAnalysisAgent(
        video_service=MagicMock(),
        tool_context=tool_context,
    )

    result = await agent.get_video_scenes("test-id")

    assert result == expected
    tool_context.execute.assert_awaited_once_with(
        "get_video_scenes",
        {"video_id": "test-id"},
    )


@pytest.mark.asyncio
async def test_get_video_metadata_failure():
    tool_context = AsyncMock(spec=ToolContext)
    tool_context.execute.return_value = ToolResult(
        success=False,
        error="Video not found",
    )

    agent = VideoAnalysisAgent(
        video_service=MagicMock(),
        tool_context=tool_context,
    )

    with pytest.raises(RuntimeError, match="Video not found"):
        await agent.get_video_metadata("test-id")

@pytest.mark.asyncio
async def test_get_video_visual_analysis():
    expected = {
        "video_id": "test-id",
        "keyframe_count": 2,
        "results": [],
    }

    tool_context = AsyncMock(spec=ToolContext)
    tool_context.execute.return_value = ToolResult(
        success=True,
        data=expected,
    )

    agent = VideoAnalysisAgent(
        video_service=MagicMock(),
        tool_context=tool_context,
    )

    result = await agent.get_video_visual_analysis("test-id")

    assert result == expected
    tool_context.execute.assert_awaited_once_with(
        "get_video_visual_analysis",
        {"video_id": "test-id"},
    )

@pytest.mark.asyncio
async def test_get_video_audio_analysis():
    expected = {
        "video_id": "test-id",
        "segments": [],
        "text": "Test transcription",
    }

    tool_context = AsyncMock(spec=ToolContext)
    tool_context.execute.return_value = ToolResult(
        success=True,
        data=expected,
    )

    agent = VideoAnalysisAgent(
        video_service=MagicMock(),
        tool_context=tool_context,
    )

    result = await agent.get_video_audio_analysis("test-id")

    assert result == expected
    tool_context.execute.assert_awaited_once_with(
        "get_video_audio_analysis",
        {"video_id": "test-id"},
    )

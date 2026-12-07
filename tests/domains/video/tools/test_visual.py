
from unittest.mock import MagicMock

import pytest

from app.domains.video.tools.visual import GetVideoVisualAnalysisTool


@pytest.mark.asyncio
async def test_get_video_visual_analysis():
    expected = {
        "video_id": "test-video-id",
        "keyframe_count": 2,
        "results": [],
    }

    video_service = MagicMock()
    video_service.analyze_video_visuals.return_value = expected

    tool = GetVideoVisualAnalysisTool(
        video_service=video_service,
    )

    result = await tool.ainvoke(
        {"video_id": "test-video-id"}
    )

    assert result.success is True
    assert result.data == expected

    video_service.analyze_video_visuals.assert_called_once_with(
        "test-video-id"
    )


@pytest.mark.asyncio
async def test_get_video_visual_analysis_invalid_input():
    tool = GetVideoVisualAnalysisTool(
        video_service=MagicMock(),
    )

    result = await tool.ainvoke({})

    assert result.success is False
    assert "Invalid tool input" in result.error

from unittest.mock import MagicMock

import pytest

from app.domains.video.tools.scenes import GetVideoScenesTool


@pytest.mark.asyncio
async def test_get_video_scenes():
    expected = {
        "video_id": "test-video-id",
        "scene_count": 2,
        "scenes": [
            {"scene_id": 0, "start": 0.0, "end": 5.0},
            {"scene_id": 1, "start": 5.0, "end": 10.0},
        ],
    }

    video_service = MagicMock()
    video_service.detect_video_scenes.return_value = expected

    tool = GetVideoScenesTool(video_service=video_service)

    result = await tool.ainvoke({"video_id": "test-video-id"})

    assert result.success is True
    assert result.data == expected

    video_service.detect_video_scenes.assert_called_once_with(
        "test-video-id"
    )


@pytest.mark.asyncio
async def test_get_video_scenes_invalid_input():
    tool = GetVideoScenesTool(video_service=MagicMock())

    result = await tool.ainvoke({})

    assert result.success is False
    assert "Invalid tool input" in result.error

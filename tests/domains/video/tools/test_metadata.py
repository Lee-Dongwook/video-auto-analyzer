import pytest

from unittest.mock import MagicMock

from app.domains.video.tools.metadata import (
    GetVideoMetadataTool,
)


@pytest.mark.asyncio
async def test_get_video_metadata():
    expected = {
        "video_id": "test-video-id",
        "duration_seconds": 120.0,
        "width": 1920,
        "height": 1080,
        "fps": 30.0,
        "frame_count": 3600,
        "video_codec": "h264",
        "has_audio": True,
    }

    video_service = MagicMock()
    video_service.get_video_metadata.return_value = expected

    tool = GetVideoMetadataTool(
        video_service=video_service,
    )

    result = await tool.ainvoke({
        "video_id": "test-video-id",
    })

    assert result.success is True
    assert result.data == expected

    video_service.get_video_metadata.assert_called_once_with(
        "test-video-id"
    )


@pytest.mark.asyncio
async def test_get_video_metadata_invalid_input():
    tool = GetVideoMetadataTool(
        video_service=MagicMock(),
    )

    result = await tool.ainvoke({})

    assert result.success is False
    assert "Invalid tool input" in result.error

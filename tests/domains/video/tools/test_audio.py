
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.domains.video.tools.audio import GetVideoAudioAnalysisTool


@pytest.mark.asyncio
async def test_get_video_audio_analysis():
    expected = {
        "video_id": "test-video-id",
        "segments": [],
        "text": "Test transcription",
    }

    video_service = MagicMock()
    video_service.analyze_video_audio = AsyncMock(
        return_value=expected,
    )

    tool = GetVideoAudioAnalysisTool(
        video_service=video_service,
    )

    result = await tool.ainvoke(
        {"video_id": "test-video-id"}
    )

    assert result.success is True
    assert result.data == expected

    video_service.analyze_video_audio.assert_awaited_once_with(
        "test-video-id"
    )


@pytest.mark.asyncio
async def test_get_video_audio_analysis_invalid_input():
    tool = GetVideoAudioAnalysisTool(
        video_service=MagicMock(),
    )

    result = await tool.ainvoke({})

    assert result.success is False
    assert "Invalid tool input" in result.error

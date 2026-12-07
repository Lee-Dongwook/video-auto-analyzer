
import pytest
from pydantic import ValidationError

from app.domains.video.schemas import (
    KeyEvent,
    VideoIntelligenceResponse,
)


def test_key_event_valid():
    event = KeyEvent(
        title="핵심 장면",
        description="사람이 걷는 장면",
        start_seconds=2.0,
        end_seconds=5.0,
        event_type="visual",
        importance=4,
        evidence_refs=[
            {
                "source": "visual_analysis",
                "locator": "scene:1",
            }
        ],
    )

    assert event.start_seconds == 2.0
    assert event.end_seconds == 5.0


def test_key_event_rejects_invalid_time_range():
    with pytest.raises(ValidationError):
        KeyEvent(
            title="잘못된 장면",
            description="시간 범위 오류",
            start_seconds=5.0,
            end_seconds=2.0,
            event_type="visual",
            importance=3,
        )


def test_key_event_rejects_invalid_importance():
    with pytest.raises(ValidationError):
        KeyEvent(
            title="장면",
            description="설명",
            start_seconds=1.0,
            end_seconds=2.0,
            event_type="visual",
            importance=6,
        )


def test_key_event_rejects_invalid_event_type():
    with pytest.raises(ValidationError):
        KeyEvent(
            title="장면",
            description="설명",
            start_seconds=1.0,
            end_seconds=2.0,
            event_type="unknown",
            importance=3,
        )


def test_intelligence_response_preserves_legacy_fields():
    result = VideoIntelligenceResponse(
        video_id="test-video",
        summary="영상 요약",
        main_topic="일상",
        key_events=["사람이 걷는다"],
        temporal_events=[],
    )

    assert result.key_events == ["사람이 걷는다"]
    assert result.temporal_events == []

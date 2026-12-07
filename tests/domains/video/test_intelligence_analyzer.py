
from unittest.mock import MagicMock

from app.domains.video.intelligence_analyzer import (
    VideoIntelligenceAnalyzer,
)

from app.domains.video.schemas import (
    KeyEvent,
    VideoIntelligenceResponse,
)


def test_build_prompt_includes_multimodal_context():
    analyzer = VideoIntelligenceAnalyzer.__new__(
        VideoIntelligenceAnalyzer
    )

    video_context = {
    "video_id": "test-video",
    "duration_seconds": 10.0,
    "timeline": [
        {
            "segment_id": "scene:1",
            "scene_number": 1,
            "start_seconds": 0.0,
            "end_seconds": 5.0,
            "visual": {
                "description": "사람이 걷고 있다.",
                "objects": ["person"],
                "actions": ["walking"],
                "mood": [],
                "tags": [],
                "keyframe_filename": "scene_1.jpg",
            },
            "transcript_segments": [],
            "semantic_tags": ["person", "walking"],
            "evidence_refs": [
                {
                    "source": "visual_analysis",
                    "locator": "scene:1",
                }
            ],
        }
    ],
}

    prompt = analyzer._build_prompt(video_context)

    assert "Temporal Understanding" in prompt
    assert "Cross-modal Correlation" in prompt
    assert "Evidence Rules" in prompt

    assert "사람이 걷고 있다." in prompt
    assert "visual_analysis" in prompt


def test_analyze_passes_full_context_to_model():
    analyzer = VideoIntelligenceAnalyzer.__new__(
        VideoIntelligenceAnalyzer
    )

    analyzer.model = MagicMock()
    analyzer.model.invoke.return_value.content = """
    {
        "summary": "사람이 걷는 장면과 인사하는 음성이 포함된 영상",
        "main_topic": "일상",
        "key_events": ["사람이 걷는다"],
        "overall_mood": ["차분함"],
        "target_audience": ["일상 콘텐츠를 선호하는 시청자"],
        "content_potential": ["브이로그"],
        "suggested_formats": ["Shorts"]
    }
    """

    context = {
        "video_id": "test-video",
        "duration_seconds": 10.0,
        "timeline": [
            {
                "start_seconds": 0.0,
                "end_seconds": 10.0,
                "visual": {
                    "description": "사람이 걷고 있다."
                },
                "transcript_segments": [],
                "evidence_refs": [],
            }
        ],
    }

    result = analyzer.analyze(context)

    assert result["video_id"] == "test-video"
    assert result["main_topic"] == "일상"

    prompt = analyzer.model.invoke.call_args.args[0]

    assert "사람이 걷고 있다." in prompt


def test_analyze_rejects_empty_timeline():
    analyzer = VideoIntelligenceAnalyzer.__new__(
        VideoIntelligenceAnalyzer
    )

    try:
        analyzer.analyze({
            "video_id": "test-video",
            "timeline": [],
        })
    except ValueError as exc:
        assert "non-empty timeline" in str(exc)
    else:
        raise AssertionError("Expected ValueError")

def test_validate_temporal_events_accepts_valid_event():
    analyzer = VideoIntelligenceAnalyzer.__new__(
        VideoIntelligenceAnalyzer
    )
    context = {
        "duration_seconds": 10.0,
        "timeline": [
            {
                "start_seconds": 0.0,
                "end_seconds": 5.0,
                "evidence_refs": [
                    {
                        "source": "visual_analysis",
                        "locator": "scene:1",
                    }
                ],
            }
        ],
    }

    result = VideoIntelligenceResponse(
        video_id="test-video",
        summary="summary",
        main_topic="topic",
        temporal_events=[
            KeyEvent(
                title="핵심 장면",
                description="사람이 걷는 장면",
                start_seconds=1.0,
                end_seconds=3.0,
                event_type="visual",
                importance=4,
                evidence_refs=[
                    {
                        "source": "visual_analysis",
                        "locator": "scene:1",
                    }
                ],
            )
        ],
    )

    analyzer._validate_temporal_events(result=result, video_context=context,)

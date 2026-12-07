
from unittest.mock import MagicMock

from app.domains.video.intelligence_analyzer import (
    VideoIntelligenceAnalyzer,
)


def test_build_prompt_includes_multimodal_context():
    analyzer = VideoIntelligenceAnalyzer.__new__(
        VideoIntelligenceAnalyzer
    )

    context = {
        "video_id": "test-video",
        "duration_seconds": 20.0,
        "language": "ko",
        "timeline": [
            {
                "segment_id": "test-video:scene:1",
                "scene_number": 1,
                "start_seconds": 0.0,
                "end_seconds": 10.0,
                "visual": {
                    "description": "사람이 걷고 있다.",
                    "objects": ["person"],
                    "actions": ["walking"],
                    "mood": ["calm"],
                    "tags": ["outdoor"],
                },
                "transcript_segments": [
                    {
                        "start_seconds": 2.0,
                        "end_seconds": 5.0,
                        "text": "안녕하세요.",
                    }
                ],
                "semantic_tags": ["outdoor", "person"],
                "evidence_refs": [
                    {
                        "source": "visual_analysis",
                        "locator": "scene:1",
                    }
                ],
            }
        ],
    }

    prompt = analyzer._build_prompt(context)

    assert "Temporal Understanding" in prompt
    assert "Cross-modal Correlation" in prompt
    assert "Evidence Rules" in prompt

    assert "사람이 걷고 있다." in prompt
    assert "안녕하세요." in prompt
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

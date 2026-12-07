
import pytest

from app.domains.video.context.fusion import TemporalFusionEngine


@pytest.fixture
def fusion_engine():
    return TemporalFusionEngine()


@pytest.fixture
def scene_data():
    return {
        "scenes": [
            {
                "scene_number": 1,
                "start_seconds": 0.0,
                "end_seconds": 10.0,
                "keyframe_filename": "scene_1.jpg",
            },
            {
                "scene_number": 2,
                "start_seconds": 10.0,
                "end_seconds": 20.0,
                "keyframe_filename": "scene_2.jpg",
            },
        ]
    }


@pytest.fixture
def visual_data():
    return {
        "scenes": [
            {
                "scene_number": 1,
                "keyframe_filename": "scene_1.jpg",
                "analysis": {
                    "description": "A person is walking.",
                    "objects": ["person"],
                    "actions": ["walking"],
                    "mood": ["calm"],
                    "tags": ["outdoor"],
                },
            },
            {
                "scene_number": 2,
                "keyframe_filename": "scene_2.jpg",
                "analysis": {
                    "description": "A person is running.",
                    "objects": ["person"],
                    "actions": ["running"],
                    "mood": ["energetic"],
                    "tags": ["sports"],
                },
            },
        ]
    }


@pytest.fixture
def audio_data():
    return {
        "language": "en",
        "segments": [
            {
                "start_seconds": 5.0,
                "end_seconds": 12.0,
                "text": "Hello there.",
            },
            {
                "start_seconds": 13.0,
                "end_seconds": 16.0,
                "text": "Let's go.",
            },
        ],
    }


def test_fuse_multimodal_data(
    fusion_engine,
    scene_data,
    visual_data,
    audio_data,
):
    result = fusion_engine.fuse(
        video_id="test-video",
        duration_seconds=20.0,
        scene_data=scene_data,
        visual_data=visual_data,
        audio_data=audio_data,
    )

    assert len(result.timeline) == 2

    first_scene = result.timeline[0]
    second_scene = result.timeline[1]

    assert first_scene.visual.description == (
        "A person is walking."
    )

    assert len(first_scene.transcript_segments) == 1

    assert len(second_scene.transcript_segments) == 2

    assert result.language == "en"


def test_fuse_without_audio(
    fusion_engine,
    scene_data,
    visual_data,
):
    result = fusion_engine.fuse(
        video_id="test-video",
        duration_seconds=20.0,
        scene_data=scene_data,
        visual_data=visual_data,
    )

    assert len(result.timeline) == 2

    for segment in result.timeline:
        assert segment.transcript_segments == []


def test_fuse_without_visual_analysis(
    fusion_engine,
    scene_data,
    audio_data,
):
    result = fusion_engine.fuse(
        video_id="test-video",
        duration_seconds=20.0,
        scene_data=scene_data,
        audio_data=audio_data,
    )

    assert len(result.timeline) == 2
    assert result.timeline[0].visual is None
    assert len(result.timeline[0].transcript_segments) == 1

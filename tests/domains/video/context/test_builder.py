
import json

import pytest

from app.domains.video.context.builder import UnifiedContextBuilder


@pytest.fixture
def analysis_dir(tmp_path):
    video_id = "test-video"
    video_dir = tmp_path / video_id
    video_dir.mkdir()

    artifacts = {
        "metadata.json": {
            "video_id": video_id,
            "duration_seconds": 20.0,
        },
        "scenes.json": {
            "video_id": video_id,
            "scene_count": 1,
            "scenes": [
                {
                    "scene_number": 1,
                    "start_seconds": 0.0,
                    "end_seconds": 20.0,
                    "keyframe_filename": "scene_1.jpg",
                }
            ],
        },
        "visual_analysis.json": {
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
                }
            ]
        },
        "transcription.json": {
            "language": "en",
            "segments": [
                {
                    "start_seconds": 2.0,
                    "end_seconds": 5.0,
                    "text": "Hello there.",
                }
            ],
        },
    }

    for filename, data in artifacts.items():
        (video_dir / filename).write_text(
            json.dumps(data),
            encoding="utf-8",
        )

    return tmp_path, video_id


def test_build_unified_video_context(analysis_dir):
    directory, video_id = analysis_dir

    builder = UnifiedContextBuilder(directory)
    result = builder.build(video_id)

    assert result.video_id == video_id
    assert result.duration_seconds == 20.0
    assert result.language == "en"

    assert len(result.timeline) == 1
    assert result.timeline[0].visual.description == (
        "A person is walking."
    )
    assert result.timeline[0].transcript_segments[0].text == (
        "Hello there."
    )


def test_build_without_optional_artifacts(tmp_path):
    video_id = "test-video"
    video_dir = tmp_path / video_id
    video_dir.mkdir()

    (video_dir / "metadata.json").write_text(
        json.dumps({"duration_seconds": 20.0}),
        encoding="utf-8",
    )

    (video_dir / "scenes.json").write_text(
        json.dumps({
            "scenes": [
                {
                    "scene_number": 1,
                    "start_seconds": 0.0,
                    "end_seconds": 20.0,
                }
            ]
        }),
        encoding="utf-8",
    )

    builder = UnifiedContextBuilder(tmp_path)
    result = builder.build(video_id)

    assert len(result.timeline) == 1
    assert result.timeline[0].visual is None
    assert result.timeline[0].transcript_segments == []


def test_build_requires_metadata(tmp_path):
    builder = UnifiedContextBuilder(tmp_path)

    with pytest.raises(FileNotFoundError):
        builder.build("missing-video")


def test_build_requires_scenes(tmp_path):
    video_id = "test-video"
    video_dir = tmp_path / video_id
    video_dir.mkdir()

    (video_dir / "metadata.json").write_text(
        json.dumps({"duration_seconds": 20.0}),
        encoding="utf-8",
    )

    builder = UnifiedContextBuilder(tmp_path)

    with pytest.raises(FileNotFoundError):
        builder.build(video_id)

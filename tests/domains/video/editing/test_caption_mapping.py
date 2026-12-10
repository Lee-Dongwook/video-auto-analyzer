
import pytest

from app.domains.video.context.schemas import (
    TranscriptContext,
    UnifiedVideoContext,
    VideoContextSegment,
)
from app.domains.video.editing.planner import EditingPlanner


@pytest.fixture
def planner():
    return EditingPlanner()


@pytest.fixture
def video_context():
    return UnifiedVideoContext(
        video_id="test-video",
        duration_seconds=20.0,
        timeline=[
            VideoContextSegment(
                segment_id="scene-1",
                scene_number=1,
                start_seconds=0.0,
                end_seconds=10.0,
                transcript_segments=[
                    TranscriptContext(
                        start_seconds=2.0,
                        end_seconds=5.0,
                        text="Hello world",
                    ),
                ],
            ),
        ],
    )


def test_build_captions_maps_overlapping_transcript(
    planner,
    video_context,
):
    captions = planner._build_captions(
        video_context=video_context,
        start_seconds=3.0,
        end_seconds=6.0,
    )

    assert len(captions) == 1
    assert captions[0].text == "Hello world"
    assert captions[0].start_seconds == 3.0
    assert captions[0].end_seconds == 5.0


def test_build_captions_excludes_non_overlapping_transcript(
    planner,
    video_context,
):
    captions = planner._build_captions(
        video_context=video_context,
        start_seconds=6.0,
        end_seconds=9.0,
    )

    assert captions == []


def test_build_captions_clips_transcript_to_segment_boundaries(
    planner,
    video_context,
):
    captions = planner._build_captions(
        video_context=video_context,
        start_seconds=1.0,
        end_seconds=4.0,
    )

    assert len(captions) == 1
    assert captions[0].start_seconds == 2.0
    assert captions[0].end_seconds == 4.0


def test_build_captions_removes_duplicate_transcripts(
    planner,
):
    transcript = TranscriptContext(
        start_seconds=2.0,
        end_seconds=5.0,
        text="Hello world",
    )

    context = UnifiedVideoContext(
        video_id="test-video",
        duration_seconds=20.0,
        timeline=[
            VideoContextSegment(
                segment_id="scene-1",
                scene_number=1,
                start_seconds=0.0,
                end_seconds=5.0,
                transcript_segments=[transcript],
            ),
            VideoContextSegment(
                segment_id="scene-2",
                scene_number=2,
                start_seconds=5.0,
                end_seconds=10.0,
                transcript_segments=[transcript],
            ),
        ],
    )

    captions = planner._build_captions(
        video_context=context,
        start_seconds=1.0,
        end_seconds=6.0,
    )

    assert len(captions) == 1
    assert captions[0].text == "Hello world"

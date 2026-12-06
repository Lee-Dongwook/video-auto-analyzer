
import pytest

from uuid import uuid4

from app.domains.timeline.schemas import (
    ClipSchema,
    ClipType,
    TrackSchema,
    TrackType,
    TimelineSchema,
)

from app.domains.timeline.service import TimelineService


@pytest.fixture
def timeline_service():
    return TimelineService()


@pytest.fixture
def timeline():
    return TimelineSchema(
        project_id=uuid4(),
        name="Test Timeline",
    )


@pytest.fixture
def video_track():
    return TrackSchema(
        name="Video Track 1",
        type=TrackType.VIDEO,
    )


@pytest.fixture
def video_clip():
    return ClipSchema(
        source_video_id=uuid4(),
        type=ClipType.VIDEO,
        source_start=0,
        source_end=5,
        timeline_start=0,
    )


def test_create_and_get_timeline(
    timeline_service,
    timeline,
):
    created = timeline_service.create_timeline(timeline)

    result = timeline_service.get_timeline(created.id)

    assert result.id == timeline.id
    assert result.name == "Test Timeline"


def test_create_duplicate_timeline(
    timeline_service,
    timeline,
):
    timeline_service.create_timeline(timeline)

    with pytest.raises(ValueError, match="already exists"):
        timeline_service.create_timeline(timeline)


def test_add_track(
    timeline_service,
    timeline,
    video_track,
):
    timeline_service.create_timeline(timeline)

    result = timeline_service.add_track(
        timeline.id,
        video_track,
    )

    assert len(result.tracks) == 1
    assert result.tracks[0].id == video_track.id


def test_add_clip(
    timeline_service,
    timeline,
    video_track,
    video_clip,
):
    timeline_service.create_timeline(timeline)
    timeline_service.add_track(timeline.id, video_track)

    result = timeline_service.add_clip(
        timeline.id,
        video_track.id,
        video_clip,
    )

    assert len(result.tracks[0].clips) == 1


def test_add_clip_with_wrong_type(
    timeline_service,
    timeline,
    video_track,
):
    timeline_service.create_timeline(timeline)
    timeline_service.add_track(timeline.id, video_track)

    audio_clip = ClipSchema(
        source_video_id=uuid4(),
        type=ClipType.AUDIO,
        source_start=0,
        source_end=5,
        timeline_start=0,
    )

    with pytest.raises(ValueError, match="cannot be added"):
        timeline_service.add_clip(
            timeline.id,
            video_track.id,
            audio_clip,
        )


def test_add_overlapping_clip(
    timeline_service,
    timeline,
    video_track,
    video_clip,
):
    timeline_service.create_timeline(timeline)
    timeline_service.add_track(timeline.id, video_track)
    timeline_service.add_clip(
        timeline.id,
        video_track.id,
        video_clip,
    )

    overlapping_clip = ClipSchema(
        source_video_id=uuid4(),
        type=ClipType.VIDEO,
        source_start=0,
        source_end=5,
        timeline_start=3,
    )

    with pytest.raises(ValueError, match="overlaps"):
        timeline_service.add_clip(
            timeline.id,
            video_track.id,
            overlapping_clip,
        )


def test_remove_clip(
    timeline_service,
    timeline,
    video_track,
    video_clip,
):
    timeline_service.create_timeline(timeline)
    timeline_service.add_track(timeline.id, video_track)
    timeline_service.add_clip(
        timeline.id,
        video_track.id,
        video_clip,
    )

    result = timeline_service.remove_clip(
        timeline.id,
        video_track.id,
        video_clip.id,
    )

    assert result.tracks[0].clips == []


def test_move_clip(
    timeline_service,
    timeline,
    video_track,
    video_clip,
):
    timeline_service.create_timeline(timeline)
    timeline_service.add_track(timeline.id, video_track)
    timeline_service.add_clip(
        timeline.id,
        video_track.id,
        video_clip,
    )

    result = timeline_service.move_clip(
        timeline.id,
        video_track.id,
        video_clip.id,
        timeline_start=10,
    )

    moved_clip = result.tracks[0].clips[0]

    assert moved_clip.timeline_start == 10
    assert moved_clip.source_start == 0
    assert moved_clip.source_end == 5


def test_timeline_duration(
    timeline_service,
    timeline,
    video_track,
    video_clip,
):
    timeline_service.create_timeline(timeline)
    timeline_service.add_track(timeline.id, video_track)
    timeline_service.add_clip(
        timeline.id,
        video_track.id,
        video_clip,
    )

    assert timeline.duration == 5

def test_update_timeline(
    timeline_service,
    timeline,
):
    timeline_service.create_timeline(timeline)

    updated = timeline.model_copy(
        update={"name": "Updated Timeline"}
    )

    result = timeline_service.update_timeline(
        timeline.id,
        updated,
    )

    assert result.name == "Updated Timeline"
    assert timeline_service.get_timeline(timeline.id).name == "Updated Timeline"


def test_update_timeline_with_different_id(
    timeline_service,
    timeline,
):
    timeline_service.create_timeline(timeline)

    updated = timeline.model_copy(
        update={"id": uuid4()}
    )

    with pytest.raises(ValueError, match="ID cannot be changed"):
        timeline_service.update_timeline(
            timeline.id,
            updated,
        )


def test_delete_timeline(
    timeline_service,
    timeline,
):
    timeline_service.create_timeline(timeline)

    timeline_service.delete_timeline(timeline.id)

    with pytest.raises(ValueError, match="not found"):
        timeline_service.get_timeline(timeline.id)

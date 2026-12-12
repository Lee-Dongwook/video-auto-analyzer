
import json
from uuid import uuid4

import pytest
from app.domains.timeline.schemas import (
    ClipSchema,
    ClipType,
    MoveClipRequest,
    SceneSegmentSchema,
    TimelineSchema,
    TrackSchema,
    TrackType,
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
    assert result.tracks[0].name == video_track.name


def test_add_clip(
    timeline_service,
    timeline,
    video_track,
    video_clip,
):
    timeline_service.create_timeline(timeline)
    video_track = timeline_service.add_track(timeline.id, video_track).tracks[-1]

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
    video_track = timeline_service.add_track(timeline.id, video_track).tracks[-1]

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
    video_track = timeline_service.add_track(timeline.id, video_track).tracks[-1]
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
    video_track = timeline_service.add_track(timeline.id, video_track).tracks[-1]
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
    video_track = timeline_service.add_track(timeline.id, video_track).tracks[-1]
    timeline_service.add_clip(
        timeline.id,
        video_track.id,
        video_clip,
    )

    result = timeline_service.move_clip(
        timeline.id,
        video_track.id,
        video_clip.id,
        MoveClipRequest(timeline_start=10),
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
    video_track = timeline_service.add_track(timeline.id, video_track).tracks[-1]
    result = timeline_service.add_clip(
        timeline.id,
        video_track.id,
        video_clip,
    )

    assert result.duration == 5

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

    with pytest.raises(ValueError, match="ID mismatch"):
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


def test_add_scenes_as_clips(
    timeline_service,
    timeline,
    video_track,
):
    timeline_service.create_timeline(timeline)
    video_track = timeline_service.add_track(timeline.id, video_track).tracks[-1]

    source_video_id = uuid4()

    scenes = [
        SceneSegmentSchema(
            scene_number=1,
            start_seconds=0,
            end_seconds=5,
            duration_seconds=5,
        ),
        SceneSegmentSchema(
            scene_number=2,
            start_seconds=5,
            end_seconds=10,
            duration_seconds=5,
        ),
        SceneSegmentSchema(
            scene_number=3,
            start_seconds=10,
            end_seconds=15,
            duration_seconds=5,
        ),
    ]

    result = timeline_service.add_scenes_as_clips(
        timeline_id=timeline.id,
        track_id=video_track.id,
        source_video_id=source_video_id,
        scenes=scenes,
    )

    clips = result.tracks[0].clips

    assert len(clips) == 3
    assert clips[0].source_video_id == source_video_id
    assert clips[0].source_start == 0
    assert clips[0].source_end == 5
    assert clips[1].timeline_start == 5
    assert clips[2].timeline_start == 10


def test_add_scenes_to_audio_track(
    timeline_service,
    timeline,
):
    audio_track = TrackSchema(
        name="Audio Track 1",
        type=TrackType.AUDIO,
    )

    timeline_service.create_timeline(timeline)
    audio_track = timeline_service.add_track(timeline.id, audio_track).tracks[-1]

    with pytest.raises(ValueError, match="video tracks"):
        timeline_service.add_scenes_as_clips(
            timeline_id=timeline.id,
            track_id=audio_track.id,
            source_video_id=uuid4(),
            scenes=[],
        )


def test_add_scenes_with_overlapping_ranges(
    timeline_service,
    timeline,
    video_track,
):
    timeline_service.create_timeline(timeline)
    video_track = timeline_service.add_track(timeline.id, video_track).tracks[-1]

    scenes = [
        SceneSegmentSchema(
            scene_number=1,
            start_seconds=0,
            end_seconds=6,
            duration_seconds=6,
        ),
        SceneSegmentSchema(
            scene_number=2,
            start_seconds=5,
            end_seconds=10,
            duration_seconds=5,
        ),
    ]

    with pytest.raises(ValueError, match="overlaps"):
        timeline_service.add_scenes_as_clips(
            timeline_id=timeline.id,
            track_id=video_track.id,
            source_video_id=uuid4(),
            scenes=scenes,
        )

    assert timeline_service.get_timeline(timeline.id).tracks[0].clips == []

def test_create_timeline_from_scene_file(timeline_service, tmp_path):
    project_id = uuid4()
    source_video_id = uuid4()

    scene_file = tmp_path / "scene.json"
    scene_file.write_text(
        json.dumps([
            {
                "scene_number": 1,
                "start_seconds": 0.0,
                "end_seconds": 5.0,
                "duration_seconds": 5.0,
                "keyframe_filename": "scene-001.jpg",
            },
            {
                "scene_number": 2,
                "start_seconds": 5.0,
                "end_seconds": 10.0,
                "duration_seconds": 5.0,
                "keyframe_filename": "scene-002.jpg",
            },
        ]),
        encoding="utf-8",
    )

    timeline = timeline_service.create_timeline_from_scene_file(
        project_id=project_id,
        source_video_id=source_video_id,
        scene_file=scene_file,
        name="Test Timeline",
    )

    assert timeline.project_id == project_id
    assert timeline.name == "Test Timeline"
    assert len(timeline.tracks) == 1
    assert len(timeline.tracks[0].clips) == 2

    first_clip = timeline.tracks[0].clips[0]
    assert first_clip.source_video_id == source_video_id
    assert first_clip.source_start == 0.0
    assert first_clip.source_end == 5.0
    assert first_clip.timeline_start == 0.0

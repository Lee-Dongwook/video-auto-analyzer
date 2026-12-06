from uuid import UUID

from fastapi import APIRouter, HTTPException, status
from pathlib import Path

from app.domains.video.scene_detector import KEYFRAME_DIR

from app.domains.timeline.schemas import CreateTimelineFromScenesRequest, TimelineSchema, TrackSchema, TrackType, ClipSchema, MoveClipRequest
from app.domains.timeline.service import TimelineService

router = APIRouter(
    prefix="/timelines",
    tags=["Timeline"],
)

timeline_service = TimelineService()

@router.post(
    "/from-scenes",
    response_model=TimelineSchema,
    status_code=status.HTTP_201_CREATED,
)
async def create_timeline_from_scenes(
    request: CreateTimelineFromScenesRequest,
):
    scene_file = KEYFRAME_DIR / str(request.source_video_id) / "scene.json"

    try:
        return timeline_service.create_timeline_from_scene_file(
            project_id=request.project_id,
            source_video_id=request.source_video_id,
            scene_file=scene_file,
            name=request.name,
        )
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scene analysis file not found. Analyze the video first.",
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

@router.post(
    "",
    response_model=TimelineSchema,
    status_code=status.HTTP_201_CREATED,
)
async def create_timeline(timeline: TimelineSchema):
    return timeline_service.create_timeline(timeline)

@router.get(
    "/{timeline_id}",
    response_model=TimelineSchema,
)
async def get_timeline(timeline_id: UUID):
    try:
        return timeline_service.get_timeline(timeline_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )

@router.patch(
    "/{timeline_id}",
    response_model=TimelineSchema,
)
async def update_timeline(
    timeline_id: UUID,
    timeline: TimelineSchema,
):
    try:
        if timeline.id != timeline_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Timeline ID mismatch",
            )

        return timeline_service.update_timeline(timeline_id, timeline)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.delete(
    "/{timeline_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_timeline(timeline_id: UUID):
    try:
        timeline_service.delete_timeline(timeline_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )

@router.post(
    "/{timeline_id}/tracks",
    response_model=TimelineSchema,
    status_code=status.HTTP_201_CREATED,
)
async def add_track(
    timeline_id: UUID,
    track: TrackSchema,
):
    try:
        return timeline_service.add_track(
            timeline_id=timeline_id,
            name=track.name,
            track_type=track.type,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )

@router.post(
    "/{timeline_id}/tracks/{track_id}/clips",
    response_model=TimelineSchema,
    status_code=status.HTTP_201_CREATED,
)
async def add_clip(
    timeline_id: UUID,
    track_id: UUID,
    clip: ClipSchema,
):
    try:
        return timeline_service.add_clip(
            timeline_id=timeline_id,
            track_id=track_id,
            clip=clip,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )

@router.delete(
    "/{timeline_id}/tracks/{track_id}/clips/{clip_id}",
    response_model=TimelineSchema,
)
async def remove_clip(
    timeline_id: UUID,
    track_id: UUID,
    clip_id: UUID,
):
    try:
        return timeline_service.remove_clip(
            timeline_id=timeline_id,
            track_id=track_id,
            clip_id=clip_id,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )

@router.patch(
    "/{timeline_id}/tracks/{track_id}/clips/{clip_id}/move",
    response_model=TimelineSchema,
)
async def move_clip(
    timeline_id: UUID,
    track_id: UUID,
    clip_id: UUID,
    request: MoveClipRequest,
):
    try:
        return timeline_service.move_clip(
            timeline_id=timeline_id,
            track_id=track_id,
            clip_id=clip_id,
            timeline_start=request.timeline_start,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


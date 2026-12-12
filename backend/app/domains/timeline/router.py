
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from app.domains.timeline.dependencies import get_timeline_service
from app.domains.timeline.schemas import (
    ClipSchema,
    CreateTimelineFromScenesRequest,
    CreateTrackRequest,
    MoveClipRequest,
    RenameTimelineRequest,
    ReorderClipRequest,
    ReorderTrackRequest,
    SplitClipRequest,
    TimelineSchema,
    TransferClipRequest,
    TrackSchema,
    TrimClipRequest,
)
from app.domains.timeline.service import TimelineService
from app.domains.video.scene_detector import KEYFRAME_DIR


router = APIRouter(
    prefix="/timelines",
    tags=["Timeline"],
)


@router.post(
    "/from-scenes",
    response_model=TimelineSchema,
    status_code=status.HTTP_201_CREATED,
)
def create_timeline_from_scenes(
    request: CreateTimelineFromScenesRequest,
    service: TimelineService = Depends(get_timeline_service),
):
    scene_file = KEYFRAME_DIR / str(request.source_video_id) / "scene.json"

    try:
        return service.create_timeline_from_scene_file(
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
def create_timeline(
    timeline: TimelineSchema,
    service: TimelineService = Depends(get_timeline_service),
):
    return service.create_timeline(timeline)


@router.get(
    "/{timeline_id}",
    response_model=TimelineSchema,
)
def get_timeline(
    timeline_id: UUID,
    service: TimelineService = Depends(get_timeline_service),
):
    try:
        return service.get_timeline(timeline_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@router.patch(
    "/{timeline_id}",
    response_model=TimelineSchema,
)
def update_timeline(
    timeline_id: UUID,
    timeline: TimelineSchema,
    service: TimelineService = Depends(get_timeline_service),
):
    if timeline.id != timeline_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Timeline ID mismatch",
        )

    try:
        return service.update_timeline(timeline_id, timeline)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@router.patch(
    "/{timeline_id}/name",
    response_model=TimelineSchema,
)
def rename_timeline(
    timeline_id: UUID,
    request: RenameTimelineRequest,
    service: TimelineService = Depends(get_timeline_service),
):
    try:
        return service.rename_timeline(timeline_id, request)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@router.delete(
    "/{timeline_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_timeline(
    timeline_id: UUID,
    service: TimelineService = Depends(get_timeline_service),
):
    try:
        service.delete_timeline(timeline_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@router.post(
    "/{timeline_id}/tracks",
    response_model=TimelineSchema,
    status_code=status.HTTP_201_CREATED,
)
def add_track(
    timeline_id: UUID,
    request: CreateTrackRequest,
    service: TimelineService = Depends(get_timeline_service),
):
    try:
        return service.add_track(timeline_id, request)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.delete(
    "/{timeline_id}/tracks/{track_id}",
    response_model=TimelineSchema,
)
def delete_track(
    timeline_id: UUID,
    track_id: UUID,
    service: TimelineService = Depends(get_timeline_service),
):
    try:
        return service.delete_track(timeline_id, track_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@router.patch(
    "/{timeline_id}/tracks/{track_id}/reorder",
    response_model=TimelineSchema,
)
def reorder_track(
    timeline_id: UUID,
    track_id: UUID,
    request: ReorderTrackRequest,
    service: TimelineService = Depends(get_timeline_service),
):
    try:
        return service.reorder_track(timeline_id, track_id, request)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.post(
    "/{timeline_id}/tracks/{track_id}/clips",
    response_model=TimelineSchema,
    status_code=status.HTTP_201_CREATED,
)
def add_clip(
    timeline_id: UUID,
    track_id: UUID,
    clip: ClipSchema,
    service: TimelineService = Depends(get_timeline_service),
):
    try:
        return service.add_clip(timeline_id, track_id, clip)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.delete(
    "/{timeline_id}/tracks/{track_id}/clips/{clip_id}",
    response_model=TimelineSchema,
)
def remove_clip(
    timeline_id: UUID,
    track_id: UUID,
    clip_id: UUID,
    service: TimelineService = Depends(get_timeline_service),
):
    try:
        return service.remove_clip(timeline_id, track_id, clip_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@router.patch(
    "/{timeline_id}/tracks/{track_id}/clips/{clip_id}/move",
    response_model=TimelineSchema,
)
def move_clip(
    timeline_id: UUID,
    track_id: UUID,
    clip_id: UUID,
    request: MoveClipRequest,
    service: TimelineService = Depends(get_timeline_service),
):
    try:
        return service.move_clip(
            timeline_id=timeline_id,
            track_id=track_id,
            clip_id=clip_id,
            request=request,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.patch(
    "/{timeline_id}/tracks/{track_id}/clips/{clip_id}/trim",
    response_model=TimelineSchema,
)
def trim_clip(
    timeline_id: UUID,
    track_id: UUID,
    clip_id: UUID,
    request: TrimClipRequest,
    service: TimelineService = Depends(get_timeline_service),
):
    try:
        return service.trim_clip(
            timeline_id=timeline_id,
            track_id=track_id,
            clip_id=clip_id,
            request=request,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.post(
    "/{timeline_id}/tracks/{track_id}/clips/{clip_id}/split",
    response_model=TimelineSchema,
)
def split_clip(
    timeline_id: UUID,
    track_id: UUID,
    clip_id: UUID,
    request: SplitClipRequest,
    service: TimelineService = Depends(get_timeline_service),
):
    try:
        return service.split_clip(
            timeline_id=timeline_id,
            track_id=track_id,
            clip_id=clip_id,
            request=request,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.patch(
    "/{timeline_id}/tracks/{track_id}/clips/{clip_id}/reorder",
    response_model=TimelineSchema,
)
def reorder_clip(
    timeline_id: UUID,
    track_id: UUID,
    clip_id: UUID,
    request: ReorderClipRequest,
    service: TimelineService = Depends(get_timeline_service),
):
    try:
        return service.reorder_clip(
            timeline_id=timeline_id,
            track_id=track_id,
            clip_id=clip_id,
            request=request,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.patch(
    "/{timeline_id}/tracks/{source_track_id}/clips/{clip_id}/transfer",
    response_model=TimelineSchema,
)
def transfer_clip(
    timeline_id: UUID,
    source_track_id: UUID,
    clip_id: UUID,
    request: TransferClipRequest,
    service: TimelineService = Depends(get_timeline_service),
):
    try:
        return service.transfer_clip(
            timeline_id=timeline_id,
            source_track_id=source_track_id,
            clip_id=clip_id,
            request=request,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

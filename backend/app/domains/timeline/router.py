from uuid import UUID
from fastapi import Depends

from app.domains.timeline.schemas import (
    ClipSchema,
    CreateTimelineFromScenesRequest,
    CreateTrackRequest,
    MoveClipRequest,
    RenameTimelineRequest,
    ReorderTrackRequest,
    TimelineSchema,
    TrackSchema,
    TransferClipRequest,
    TrimClipRequest,
    SplitClipRequest,
    ReorderClipRequest,
)
from app.domains.timeline.service import TimelineService
from app.domains.timeline.dependencies import get_timeline_service, timeline_service
from app.domains.video.scene_detector import KEYFRAME_DIR
from fastapi import APIRouter, HTTPException, status

router = APIRouter(
    prefix="/timelines",
    tags=["Timeline"],
)

@router.post(
    "/from-scenes",
    response_model=TimelineSchema,
    status_code=status.HTTP_201_CREATED,
)
async def create_timeline_from_scenes(
    request: CreateTimelineFromScenesRequest,
    timeline_service: TimelineService = Depends(get_timeline_service),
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
async def create_timeline(timeline: TimelineSchema, timeline_service: TimelineService = Depends(get_timeline_service),):
    return timeline_service.create_timeline(timeline)

@router.get(
    "/{timeline_id}",
    response_model=TimelineSchema,
)
async def get_timeline(timeline_id: UUID, timeline_service: TimelineService = Depends(get_timeline_service),):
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
    timeline_service: TimelineService = Depends(get_timeline_service),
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
async def delete_timeline(timeline_id: UUID, timeline_service: TimelineService = Depends(get_timeline_service),):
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
    timeline_service: TimelineService = Depends(get_timeline_service),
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
    timeline_service: TimelineService = Depends(get_timeline_service),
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
    timeline_service: TimelineService = Depends(get_timeline_service),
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
def move_clip(
    timeline_id: UUID,
    track_id: UUID,
    clip_id: UUID,
    request: MoveClipRequest,
    timeline_service: TimelineService = Depends(get_timeline_service),
):
    return timeline_service.move_clip(
        timeline_id=timeline_id,
        track_id=track_id,
        clip_id=clip_id,
        request=request,
    )

@router.patch(
    "/{timeline_id}/tracks/{track_id}/clips/{clip_id}/trim",
    response_model=TimelineSchema,
)
def trim_clip(
    timeline_id: UUID,
    track_id: UUID,
    clip_id: UUID,
    request: TrimClipRequest,
) -> TimelineSchema:
    return timeline_service.trim_clip(
        timeline_id=timeline_id,
        track_id=track_id,
        clip_id=clip_id,
        request=request,
    )

@router.post(
    "/{timeline_id}/tracks/{track_id}/clips/{clip_id}/split",
    response_model=TimelineSchema,
)
def split_clip(
    timeline_id: UUID,
    track_id: UUID,
    clip_id: UUID,
    request: SplitClipRequest,
) -> TimelineSchema:
    return timeline_service.split_clip(
        timeline_id=timeline_id,
        track_id=track_id,
        clip_id=clip_id,
        request=request,
    )

@router.patch(
    "/{timeline_id}/tracks/{track_id}/clips/{clip_id}/reorder",
    response_model=TimelineSchema,
)
def reorder_clip(
    timeline_id: UUID,
    track_id: UUID,
    clip_id: UUID,
    request: ReorderClipRequest,
) -> TimelineSchema:
    return timeline_service.reorder_clip(
        timeline_id=timeline_id,
        track_id=track_id,
        clip_id=clip_id,
        request=request,
    )

@router.post(
    "/{timeline_id}/tracks",
    response_model=TimelineSchema,
)
def add_track(
    timeline_id: UUID,
    request: CreateTrackRequest,
) -> TimelineSchema:
    return timeline_service.add_track(timeline_id, request)

@router.delete(
    "/{timeline_id}/tracks/{track_id}",
    response_model=TimelineSchema,
)
def delete_track(
    timeline_id: UUID,
    track_id: UUID,
) -> TimelineSchema:
    return timeline_service.delete_track(timeline_id, track_id)

@router.patch(
    "/{timeline_id}/tracks/{track_id}/reorder",
    response_model=TimelineSchema,
)
def reorder_track(
    timeline_id: UUID,
    track_id: UUID,
    request: ReorderTrackRequest,
) -> TimelineSchema:
    return timeline_service.reorder_track(
        timeline_id,
        track_id,
        request,
    )

@router.patch("/{timeline_id}")
def rename_timeline(
    timeline_id: UUID,
    request: RenameTimelineRequest,
    service: TimelineService = Depends(get_timeline_service),
):
    return service.rename_timeline(timeline_id, request)

@router.patch(
    "/{timeline_id}/tracks/{source_track_id}/clips/{clip_id}/transfer"
)
def transfer_clip(
    timeline_id: UUID,
    source_track_id: UUID,
    clip_id: UUID,
    request: TransferClipRequest,
    service: TimelineService = Depends(get_timeline_service),
):
    return service.transfer_clip(
        timeline_id=timeline_id,
        source_track_id=source_track_id,
        clip_id=clip_id,
        request=request,
    )

from uuid import UUID

from app.domains.timeline.schemas import (
    ClipSchema,
    ClipType,
    TimelineCaptionSchema,
    TimelineSchema,
    TrackSchema,
    TrackType,
)
from app.domains.video.editing.schemas import EditingPlan


def convert_editing_plan_to_timeline(
    plan: EditingPlan,
    project_id: UUID,
) -> TimelineSchema:
    source_video_id = UUID(plan.video_id)

    segments = sorted(
        plan.segments,
        key=lambda segment: segment.sequence_order,
    )

    clips: list[ClipSchema] = []
    captions: list[TimelineCaptionSchema] = []

    timeline_cursor = 0.0

    for segment in segments:
        segment_duration = (
            segment.source_end_seconds
            - segment.source_start_seconds
        )

        clips.append(
            ClipSchema(
                source_video_id=source_video_id,
                source_start=segment.source_start_seconds,
                source_end=segment.source_end_seconds,
                timeline_start=timeline_cursor,
                type=ClipType.VIDEO,
            )
        )

        for caption in segment.captions:
            captions.append(
                TimelineCaptionSchema(
                    text=caption.text,
                    start_seconds=(
                        timeline_cursor
                        + caption.start_seconds
                        - segment.source_start_seconds
                    ),
                    end_seconds=(
                        timeline_cursor
                        + caption.end_seconds
                        - segment.source_start_seconds
                    ),
                )
            )
        
        timeline_cursor += segment_duration

    video_track = TrackSchema(
        name="Video 1",
        type=TrackType.VIDEO,
        clips=clips,
    )

    return TimelineSchema(
        project_id=project_id,
        name=plan.title,
        tracks=[video_track],
        captions=captions,
    )

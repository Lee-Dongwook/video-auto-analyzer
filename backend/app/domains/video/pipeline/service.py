from uuid import UUID

from app.domains.timeline.schemas import TimelineSchema
from app.domains.timeline.service import TimelineService
from app.domains.video.context.schemas import UnifiedVideoContext
from app.domains.video.converters.editing_plan_to_timeline import (
    convert_editing_plan_to_timeline,
)
from app.domains.video.editing.planner import EditingPlanner
from app.domains.video.editing.schemas import EditingFormat
from app.domains.video.pipeline.schemas import VideoProductionResponse
from app.domains.video.schemas import VideoIntelligenceResponse


class VideoProductionPipeline:
    def __init__(
        self,
        editing_planner: EditingPlanner | None = None,
        timeline_service: TimelineService | None = None,
    ):
        self.editing_planner = editing_planner or EditingPlanner()
        self.timeline_service = timeline_service or TimelineService()
    
    def create_production(
        self,
        video_context: UnifiedVideoContext,
        intelligence: VideoIntelligenceResponse,
        editing_format: EditingFormat,
        project_id: UUID,
    ) -> VideoProductionResponse:
        editing_plan = self.editing_planner.plan(
            video_context=video_context,
            intelligence=intelligence,
            editing_format=editing_format,
        )

        timeline = convert_editing_plan_to_timeline(
            plan=editing_plan,
            project_id=project_id,
        )

        saved_timeline = self.timeline_service.create_timeline(timeline)

        return VideoProductionResponse(
            editing_plan=editing_plan,
            timeline=saved_timeline,
        )

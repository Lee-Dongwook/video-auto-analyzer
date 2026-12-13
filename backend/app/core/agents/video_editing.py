from uuid import UUID

from app.core.agents.base import BaseAgent
from app.core.state import GraphState
from app.core.tools import ToolContext
from app.domains.timeline.dependencies import get_timeline_service
from app.domains.timeline.service import TimelineService
from app.domains.video.editing.schemas import EditingFormat
from app.domains.video.pipeline.service import VideoProductionPipeline
from app.domains.video.service import VideoService


class VideoEditingAgent(BaseAgent):
    def __init__(
        self,
        video_service: VideoService | None = None,
        timeline_service: TimelineService | None = None,
        production_pipeline: VideoProductionPipeline | None = None,
        tool_context: ToolContext | None = None,
    ) -> None:
        super().__init__(
            name="video_editing",
            tool_context=tool_context,
        )
        self.video_service = video_service or VideoService()
        self.timeline_service = (
            timeline_service or get_timeline_service()
        )
        self.production_pipeline = (
            production_pipeline
            or VideoProductionPipeline(
                timeline_service=self.timeline_service,
            )
        )
    
    async def execute(self, state: GraphState) -> list[str]:
        project_id = state.get("project_id")
        source_video_ids = state.get("source_video_ids", [])
        requirements = state.get("requirements", {})

        if not project_id:
            raise ValueError(
                "Video Editing Agent requires a project ID."
            )

        if not source_video_ids:
            raise ValueError(
                "Video Editing Agent requires at least one source video."
            )

        if len(source_video_ids) != 1:
            raise ValueError(
                "Video production currently supports one source video per execution."
            )
        video_id = source_video_ids[0]

        video_context, intelligence = (
            self.video_service.get_video_production_inputs(
                video_id
            )
        )

        editing_format = EditingFormat(
            requirements.get("editing_format", "shorts")
        )

        production = self.production_pipeline.create_production(
            video_context=video_context,
            intelligence=intelligence,
            editing_format=editing_format,
            project_id=UUID(project_id),
        )

        state["editing_plan"] = (
            production.editing_plan.model_dump(mode="json")
        )
        state["timeline_id"] = str(production.timeline.id)

        return [
            f"timeline:{production.timeline.id}",
        ]

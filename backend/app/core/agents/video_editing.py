from uuid import UUID

from app.core.agents.base import BaseAgent
from app.core.state import GraphState
from app.domains.timeline.service import TimelineService

class VideoEditingAgent(BaseAgent):
    def __init__(
        self,
        timeline_service: TimelineService | None = None,
    ) -> None:
        super().__init__("video_editing")
        self.timeline_service = timeline_service or TimelineService()
    
    async def execute(self, state: GraphState) -> list[str]:
        project_id = state.get("project_id")
        source_video_ids = state.get("source_video_ids", [])

        if not project_id:
            raise ValueError(
                "Video Editing Agent requires a project ID."
            )

        if not source_video_ids:
            raise ValueError(
                "Video Editing Agent requires at least one source video."
            )
        
        # Scene manifest resolution will be connected here.
        # TimelineService handles actual timeline generation.

        return []


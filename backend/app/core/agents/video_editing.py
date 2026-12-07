from pathlib import Path
from uuid import UUID

from app.core.agents.base import BaseAgent
from app.core.state import AgentName, GraphState
from app.domains.timeline.service import TimelineService
from backend.app.core.tools import ToolContext

STORAGE_DIR = (
    Path(__file__).resolve().parents[3]
    / "storage"
)

class VideoEditingAgent(BaseAgent):
    def __init__(
        self,
        timeline_service: TimelineService | None = None,
        tool_context: ToolContext | None = None,
    ) -> None:
        super().__init__(
            name=AgentName.VIDEO_EDITING,
            tool_context=tool_context,
        )
        self.timeline_service = timeline_service or TimelineService()
    
    async def execute(self, state: GraphState) -> list[str]:
        project_id = state.get("project_id")
        source_video_ids = state.get("source_video_ids", [])
        input_refs = state.get("input_refs", [])

        if not project_id:
            raise ValueError(
                "Video Editing Agent requires a project ID."
            )

        if not source_video_ids:
            raise ValueError(
                "Video Editing Agent requires at least one source video."
            )
        
        scene_refs = {
            ref.split(":")[1]
            for ref in input_refs
            if ref.startswith("analysis:")
            and ref.endswith(":scenes")
        }

        output_refs: list[str] = []

        for video_id in source_video_ids:
            if video_id not in scene_refs:
                raise ValueError(
                    f"Scene analysis reference not found: {video_id}"
                )
            
            scene_file = (
                STORAGE_DIR
                / "keyframes"
                / video_id
                / "scene.json"
            )

            timeline = self.timeline_service.create_timeline_from_scene_file(
                project_id=UUID(project_id),
                source_video_id=UUID(video_id),
                scene_file=scene_file,
            )

            output_refs.append(
                f"timeline:{timeline.id}"
            )

        return output_refs


from app.core.agents.base import BaseAgent
from app.core.state import AgentName, GraphState
from app.domains.video.service import VideoService
from app.core.tools.context import ToolContext

class VideoAnalysisAgent(BaseAgent):
    def __init__(
        self,
        video_service: VideoService | None = None,
        tool_context: ToolContext | None = None,
    ) -> None:
        super().__init__(
            name=AgentName.VIDEO_ANALYSIS,
            tool_context=tool_context,
        )
        self.video_service = video_service or VideoService()

    async def execute(self, state: GraphState) -> list[str]:
        source_video_ids = state.get("source_video_ids", [])

        if not source_video_ids:
            raise ValueError(
                "Video Analysis Agent requires at least one source video."
            )

        output_refs: list[str] = []

        for video_id in source_video_ids:
            result = await self.video_service.analyze_video_async(video_id)

            if result.get("status") != "completed":
                raise RuntimeError(
                    f"Video analysis failed for video: {video_id}"
                )
            output_refs.extend(result.get("output_refs", []))
        
        return output_refs

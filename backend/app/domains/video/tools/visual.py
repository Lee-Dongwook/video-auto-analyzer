import asyncio

from pydantic import BaseModel, Field

from app.core.tools.base import BaseTool
from app.domains.video.service import VideoService

class GetVideoVisualAnalysisInput(BaseModel):
    video_id: str = Field(
        ...,
        description="UUID of the uploaded video.",
    )

class GetVideoVisualAnalysisTool(BaseTool):
    name = "get_video_visual_analysis"
    description = (
        "Retrieve visual analysis results for a video, "
        "including visual descriptions of its keyframes."
    )
    args_schema = GetVideoVisualAnalysisInput

    def __init__(
        self,
        video_service: VideoService | None = None,
    ) -> None:
        self.video_service = video_service or VideoService()

    async def execute(self, video_id: str) -> dict:
        return await asyncio.to_thread(
            self.video_service.analyze_video_visuals,
            video_id,
        )


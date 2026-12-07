
from pydantic import BaseModel, Field

from app.core.tools.base import BaseTool
from app.domains.video.service import VideoService

class GetVideoAudioAnalysisInput(BaseModel):
    video_id: str = Field(
        ...,
        description="UUID of the uploaded video.",
    )


class GetVideoAudioAnalysisTool(BaseTool):
    name = "get_video_audio_analysis"
    description = (
        "Retrieve audio analysis results for a video, "
        "including transcription and transcript segments."
    )
    args_schema = GetVideoAudioAnalysisInput

    def __init__(
        self,
        video_service: VideoService | None = None,
    ) -> None:
        self.video_service = video_service or VideoService()

    async def execute(self, video_id: str) -> dict:
        return await self.video_service.analyze_video_audio(video_id)

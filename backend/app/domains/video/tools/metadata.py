
from pydantic import BaseModel, Field

from app.core.tools.base import BaseTool
from app.domains.video.service import VideoService

class GetVideoMetadataInput(BaseModel):
    video_id: str = Field(
        ...,
        description="UUID of the uploaded video.",
    )


class GetVideoMetadataTool(BaseTool):
    name = "get_video_metadata"
    description = (
        "Retrieve video metadata including duration, resolution, "
        "FPS, frame count, codec, and audio availability."
    )
    args_schema = GetVideoMetadataInput

    def __init__(
        self,
        video_service: VideoService | None = None,
    ) -> None:
        self.video_service = video_service or VideoService()

    async def execute(self, video_id: str) -> dict:
        return self.video_service.get_video_metadata(video_id)



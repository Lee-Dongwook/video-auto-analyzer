import asyncio

from pydantic import BaseModel, Field

from app.core.tools.base import BaseTool
from app.domains.video.service import VideoService


class GetVideoScenesInput(BaseModel):
    video_id: str = Field(
        ...,
        description="UUID of the uploaded video.",
    )


class GetVideoScenesTool(BaseTool):
    name = "get_video_scenes"
    description = (
        "Retrieve detected video scenes, including scene count "
        "and scene boundaries."
    )
    args_schema = GetVideoScenesInput

    def __init__(
        self,
        video_service: VideoService | None = None,
    ) -> None:
        self.video_service = video_service or VideoService()

    async def execute(self, video_id: str) -> dict:
        return await asyncio.to_thread(
            self.video_service.detect_video_scenes,
            video_id,
        )

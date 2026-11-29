from fastapi import APIRouter, File, UploadFile

from app.domains.video.schemas import VideoUploadResponse
from app.domains.video.service import VideoService

router = APIRouter(prefix="/videos", tags=["Video"])

video_service = VideoService()


@router.post(
    "",
    response_model=VideoUploadResponse,
    status_code=201,
)
async def upload_video(
    file: UploadFile = File(...),
) -> VideoUploadResponse:
    result = await video_service.upload_video(file)

    return VideoUploadResponse(**result)

from app.domains.video.schemas import (
    AudioAnalysisResponse,
    SceneDetectionResponse,
    VideoIntelligenceResponse,
    VideoMetadataResponse,
    VideoUploadResponse,
    VideoVisualAnalysisResponse,
)
from app.domains.video.service import VideoService
from fastapi import APIRouter, File, UploadFile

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

@router.get(
    "/{video_id}/metadata",
    response_model=VideoMetadataResponse,
)
def get_video_metadata(
    video_id: str,
) -> VideoMetadataResponse:
    result = video_service.get_video_metadata(video_id)

    return VideoMetadataResponse(**result)

@router.post(
    "/{video_id}/scenes",
    response_model=SceneDetectionResponse,
)
def detect_video_scenes(
    video_id: str,
) -> SceneDetectionResponse:
    result = video_service.detect_video_scenes(video_id)

    return SceneDetectionResponse(**result)

@router.post(
    "/{video_id}/visual-analysis",
    response_model=VideoVisualAnalysisResponse,
)
def analyze_video_visuals(
    video_id: str,
) -> VideoVisualAnalysisResponse:
    result = video_service.analyze_video_visuals(video_id)

    return VideoVisualAnalysisResponse(**result)

@router.post(
    "/{video_id}/audio-analysis",
    response_model=AudioAnalysisResponse,
)
def analyze_video_audio(
    video_id: str,
) -> AudioAnalysisResponse:
    result = video_service.analyze_video_audio(video_id)

    return AudioAnalysisResponse(**result)

@router.post(
    "/{video_id}/intelligence",
    response_model=VideoIntelligenceResponse,
)
def analyze_video_intelligence(
    video_id: str,
) -> VideoIntelligenceResponse:
    result = video_service.analyze_video_intelligence(video_id)
    return VideoIntelligenceResponse(**result)

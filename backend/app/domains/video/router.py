from app.domains.timeline.dependencies import get_timeline_service
from app.domains.video.editing.schemas import CreateProductionRequest
from app.domains.video.pipeline.schemas import VideoProductionResponse
from app.domains.video.pipeline.service import VideoProductionPipeline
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
async def analyze_video_audio(
    video_id: str,
) -> AudioAnalysisResponse:
    result = await video_service.analyze_video_audio(video_id)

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

@router.post(
    "/{video_id}/produce",
    response_model=VideoProductionResponse,
)
def create_video_production(
    video_id: str,
    request: CreateProductionRequest,
) -> VideoProductionResponse:
    video_context, intelligence = (
        video_service.get_video_production_inputs(video_id)
    )

    pipeline = VideoProductionPipeline(
        timeline_service=get_timeline_service(),
    )

    return pipeline.create_production(
        video_context=video_context,
        intelligence=intelligence,
        editing_format=request.editing_format,
        project_id=request.project_id,
    )

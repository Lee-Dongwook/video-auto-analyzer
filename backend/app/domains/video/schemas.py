from pydantic import BaseModel


class VideoUploadResponse(BaseModel):
    video_id: str
    filename: str
    content_type: str
    size: int
    status: str

class VideoMetadataResponse(BaseModel):
    video_id: str
    duration_seconds: float
    width: int
    height: int
    fps: float
    frame_count: int
    video_codec: str
    has_audio: bool


class SceneResponse(BaseModel):
    scene_number: int
    start_seconds: float
    end_seconds: float
    duration_seconds: float
    keyframe_filename: str

class SceneDetectionResponse(BaseModel):
    video_id: str
    scene_count: int
    scenes: list[SceneResponse]

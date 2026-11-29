from pydantic import BaseModel, Field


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

class SceneVisualAnalysis(BaseModel):
    description: str
    objects: list[str] = Field(default_factory=list)
    actions: list[str] = Field(default_factory=list)
    mood: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)

class SceneAnalysisResponse(BaseModel):
    scene_number: int
    start_seconds: float
    end_seconds: float
    keyframe_filename: str
    analysis: SceneVisualAnalysis

class VideoVisualAnalysisResponse(BaseModel):
    video_id: str
    scene_count: int
    scenes: list[SceneAnalysisResponse]

class TranscriptSegment(BaseModel):
    start_seconds: float
    end_seconds: float
    text: str

class AudioAnalysisResponse(BaseModel):
    video_id: str
    language: str | None = None
    language_probability: float | None = None
    transcript: str
    segments: list[TranscriptSegment] = Field(default_factory=list)


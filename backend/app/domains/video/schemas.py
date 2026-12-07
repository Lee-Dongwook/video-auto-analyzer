from typing import Literal

from pydantic import BaseModel, Field, model_validator


class KeyEventEvidence(BaseModel):
    source: str
    locator: str

class KeyEvent(BaseModel):
    title: str
    description: str

    start_seconds: float = Field(ge=0)
    end_seconds: float = Field(gt=0)

    event_type: Literal["visual","audio","multimodal"]
    importance: int = Field(ge=1, le=5)

    evidence_refs: list[KeyEventEvidence] = Field(
        default_factory=list
    )

    @model_validator(mode="after")
    def validate_time_range(self):
        if self.end_seconds <= self.start_seconds:
            raise ValueError(
                "Event end time must be greater than start time."
            )

        return self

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

class VideoTimelineItem(BaseModel):
    start_seconds: float
    end_seconds: float

    visual_description: str | None = None
    objects: list[str] = Field(default_factory=list)
    actions: list[str] = Field(default_factory=list)
    mood: list[str] = Field(default_factory=list)

    transcript_segments: list[TranscriptSegment] = Field(
        default_factory=list
    )


class VideoContextResponse(BaseModel):
    video_id: str
    duration_seconds: float
    language: str | None = None
    timeline: list[VideoTimelineItem] = Field(default_factory=list)


class VideoIntelligenceResponse(BaseModel):
    video_id: str

    summary: str
    main_topic: str

    key_events: list[str] = Field(default_factory=list)

    temporal_events: list[KeyEvent] = Field(
        default_factory=list
    )

    overall_mood: list[str] = Field(default_factory=list)
    target_audience: list[str] = Field(default_factory=list)

    content_potential: list[str] = Field(default_factory=list)
    suggested_formats: list[str] = Field(default_factory=list)

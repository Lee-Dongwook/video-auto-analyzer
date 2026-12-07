
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class VisualContext(BaseModel):
    description: str

    objects: list[str] = Field(default_factory=list)
    actions: list[str] = Field(default_factory=list)
    mood: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)

    keyframe_filename: str | None = None


class TranscriptContext(BaseModel):
    start_seconds: float = Field(ge=0)
    end_seconds: float = Field(ge=0)
    text: str

    @model_validator(mode="after")
    def validate_time_range(self):
        if self.end_seconds < self.start_seconds:
            raise ValueError(
                "Transcript end time must be greater than or equal to start time."
            )
        return self


class EvidenceReference(BaseModel):
    source: Literal[
        "scenes",
        "visual_analysis",
        "transcription",
    ]

    locator: str


class VideoContextSegment(BaseModel):
    segment_id: str
    scene_number: int

    start_seconds: float = Field(ge=0)
    end_seconds: float = Field(ge=0)

    visual: VisualContext | None = None

    transcript_segments: list[TranscriptContext] = Field(
        default_factory=list
    )

    semantic_tags: list[str] = Field(default_factory=list)

    evidence_refs: list[EvidenceReference] = Field(
        default_factory=list
    )

    @model_validator(mode="after")
    def validate_time_range(self):
        if self.end_seconds <= self.start_seconds:
            raise ValueError(
                "Scene end time must be greater than start time."
            )
        return self


class UnifiedVideoContext(BaseModel):
    video_id: str
    duration_seconds: float = Field(ge=0)

    language: str | None = None

    timeline: list[VideoContextSegment] = Field(
        default_factory=list
    )

    @model_validator(mode="after")
    def validate_timeline_order(self):
        previous_start = -1.0

        for segment in self.timeline:
            if segment.start_seconds < previous_start:
                raise ValueError(
                    "Timeline segments must be sorted by start time."
                )

            if segment.end_seconds > self.duration_seconds:
                raise ValueError(
                    "Timeline segment exceeds video duration."
                )

            previous_start = segment.start_seconds

        return self

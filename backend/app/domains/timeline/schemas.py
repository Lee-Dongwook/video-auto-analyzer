from enum import Enum
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, model_validator


class TrackType(str, Enum):
    VIDEO = "video"
    AUDIO = "audio"

class ClipType(str, Enum):
    VIDEO = "video"
    AUDIO = "audio"

class ClipSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: UUID = Field(default_factory=uuid4)

    source_video_id: UUID

    source_start: float = Field(ge=0)
    source_end: float = Field(gt=0)

    timeline_start: float = Field(ge=0)
    type: ClipType

    @model_validator(mode="after")
    def validate_source_range(self):
        if self.source_end <= self.source_start:
            raise ValueError(
                "source_end must be grater than source_start"
            )
        return self

    @property
    def duration(self) -> float:
        return self.source_end - self.source_start
    
    @property
    def timeline_end(self) -> float:
        return self.timeline_start + self.duration

class TrackSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: UUID = Field(default_factory=uuid4)

    name: str
    type: TrackType

    clips: list[ClipSchema] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_clip_types(self):
        for clip in self.clips:
            if clip.type.value != self.type.value:
                raise ValueError(
                    f"{clip.type.value} clip cannot be added "
                    f"to {self.type.value} track"
                )
        return self
class TimelineCaptionSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str = Field(min_length=1)
    start_seconds: float = Field(ge=0)
    end_seconds: float = Field(gt=0)

    @model_validator(mode="after")
    def validate_time_range(self):
        if self.end_seconds <= self.start_seconds:
            raise ValueError(
                "end_seconds must be greater than start_seconds."
            )
        
        return self

class TimelineSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: UUID = Field(default_factory=uuid4)

    project_id: UUID

    name: str = "Untitled Timeline"

    tracks: list[TrackSchema] = Field(default_factory=list)
    captions: list[TimelineCaptionSchema] = Field(default_factory=list)

    @property
    def duration(self) -> float:
        return max(
            (
                clip.timeline_end
                for track in self.tracks
                for clip in track.clips
            ),
            default=0.0,
        )

class SceneSegmentSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scene_number: int = Field(ge=1)

    start_seconds: float = Field(ge=0)
    end_seconds: float = Field(gt=0)

    duration_seconds: float = Field(gt=0)

    keyframe_filename: str | None = None

    @model_validator(mode="after")
    def validate_duration(self):
        if self.end_seconds <= self.start_seconds:
            raise ValueError(
                "end_seconds must be grater than start_seconds"
            )
        
        actual_duration = self.end_seconds - self.start_seconds

        if abs(actual_duration - self.duration_seconds) > 0.01:
            raise ValueError(
                "duration_seconds does not match scene time range"
            )
        
        return self

class MoveClipRequest(BaseModel):
    timeline_start: float = Field(ge=0)

class SplitClipRequest(BaseModel):
    split_at: float = Field(ge=0)

class ReorderClipRequest(BaseModel):
    target_index: int = Field(ge=0)

class CreateTrackRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    type: TrackType

class ReorderTrackRequest(BaseModel):
    target_index: int = Field(ge=0)

class TrimClipRequest(BaseModel):
    source_start: float = Field(ge=0)
    source_end: float = Field(gt=0)

    @model_validator(mode="after")
    def validate_source_range(self):
        if self.source_end <= self.source_start:
            raise ValueError(
                "source_end must be greater than source_start"
            )
        return self

class CreateTimelineFromScenesRequest(BaseModel):
    project_id: UUID
    source_video_id: UUID
    name: str = Field(default="Untitled Timeline")

class RenameTimelineRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)

class TransferClipRequest(BaseModel):
    target_track_id: UUID
    timeline_start: float = Field(ge=0)

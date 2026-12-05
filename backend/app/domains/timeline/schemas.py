from enum import Enum
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, ConfigDict

class TrackType(str, Enum):
    VIDEO = "video"
    AUDIO = "audio"

class ClipSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: UUID = Field(default_factory=uuid4)

    source_video_id: UUID

    source_start: float = Field(ge=0)
    source_end: float = Field(gt=0)

    timeline_start: float = Field(ge=0)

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

class TimelineSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: UUID = Field(default_factory=uuid4)

    project_id: UUID

    name: str = "Untitled Timeline"

    tracks: list[TrackSchema] = Field(default_factory=list)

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


from datetime import datetime
from enum import StrEnum
from uuid import UUID

from pydantic import BaseModel, Field


class RenderStatus(StrEnum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class RenderFormat(StrEnum):
    MP4 = "mp4"
    MOV = "mov"
    WEBM = "webm"


class RenderResolution(StrEnum):
    SD_480P = "480p"
    HD_720P = "720p"
    FULL_HD_1080P = "1080p"
    UHD_4K = "2160p"


class RenderQuality(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class RenderRequest(BaseModel):
    timeline_id: UUID

    format: RenderFormat = RenderFormat.MP4
    resolution: RenderResolution = RenderResolution.FULL_HD_1080P
    fps: int = Field(default=30, ge=1, le=120)
    quality: RenderQuality = RenderQuality.MEDIUM


class RenderResultSchema(BaseModel):
    output_path: str
    output_format: RenderFormat
    resolution: RenderResolution
    duration: float = Field(ge=0)
    file_size: int = Field(ge=0)


class RenderJobSchema(BaseModel):
    id: UUID
    project_id: UUID
    timeline_id: UUID

    status: RenderStatus = RenderStatus.PENDING
    request: RenderRequest

    result: RenderResultSchema | None = None
    error_message: str | None = None

    created_at: datetime
    started_at: datetime | None = None
    completed_at: datetime | None = None

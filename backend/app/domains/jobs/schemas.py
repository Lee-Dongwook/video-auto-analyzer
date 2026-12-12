from datetime import datetime, timezone
from enum import StrEnum

from pydantic import BaseModel, Field


class JobType(StrEnum):
    ANALYSIS = "analysis"
    RENDERING = "rendering"
    PUBLISHING = "publishing"

class JobStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"

class JobCreateResponse(BaseModel):
    job_id: str
    task_id: str
    job_type: JobType
    status: JobStatus

class JobRecord(BaseModel):
    job_id: str
    task_id: str
    job_type: JobType
    status: JobStatus = JobStatus.QUEUED

    progress: int = Field(default=0, ge=0, le=100)

    current_stage: str | None = None
    message: str | None = None

    result: dict | None = None
    error: str | None = None

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    started_at: datetime | None = None
    finished_at: datetime | None = None

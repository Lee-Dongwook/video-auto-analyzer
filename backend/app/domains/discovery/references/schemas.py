
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.domains.discovery.content.schemas import (
    ContentPlatform,
    ContentMetadata,
    ResolvedContent,
)


class ReferenceVideoCreate(BaseModel):
    project_id: str
    platform: ContentPlatform
    content_id: str
    source_url: str

    title: str
    description: str = ""
    channel_name: str | None = None
    thumbnail_url: str | None = None
    duration_seconds: int | None = None
    published_at: datetime | None = None
    view_count: int | None = None


class ReferenceVideoSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    project_id: str
    platform: ContentPlatform
    content_id: str
    source_url: str

    title: str
    description: str
    channel_name: str | None = None
    thumbnail_url: str | None = None
    duration_seconds: int | None = None
    published_at: datetime | None = None
    view_count: int | None = None

    access_status: str
    created_at: datetime
    updated_at: datetime

class SaveReferenceRequest(BaseModel):
    project_id: str
    content: ResolvedContent
    metadata: ContentMetadata

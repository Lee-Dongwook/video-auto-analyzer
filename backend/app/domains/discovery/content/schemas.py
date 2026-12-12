
from enum import Enum
from datetime import datetime

from pydantic import BaseModel, Field


class ContentPlatform(str, Enum):
    YOUTUBE = "youtube"
    TIKTOK = "tiktok"
    INSTAGRAM = "instagram"
    VIMEO = "vimeo"
    PEXELS = "pexels"
    PIXABAY = "pixabay"
    UNKNOWN = "unknown"


class ContentType(str, Enum):
    CREATIVE_REFERENCE = "creative_reference"
    STOCK_FOOTAGE = "stock_footage"
    UNKNOWN = "unknown"


class ResolvedContent(BaseModel):
    platform: ContentPlatform
    content_type: ContentType
    content_id: str | None = None
    original_url: str

class ContentMetadata(BaseModel):
    platform: ContentPlatform
    content_id: str
    title: str
    description: str = ""

    channel_name: str | None = None
    thumbnail_url: str | None = None

    duration_seconds: int | None = None
    published_at: datetime | None = None

    view_count: int | None = None
    source_url: str

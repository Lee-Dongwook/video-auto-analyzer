
from enum import Enum

from pydantic import BaseModel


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

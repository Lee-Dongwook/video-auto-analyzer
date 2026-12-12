from datetime import datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field, HttpUrl


class DiscoveryType(StrEnum):
    STOCK_FOOTAGE = "stock_footage"
    CREATIVE_REFERENCE = "creative_reference"


class DiscoveryPlatform(StrEnum):
    PEXELS = "pexels"
    PIXABAY = "pixabay"
    YOUTUBE = "youtube"
    TIKTOK = "tiktok"


class VideoOrientation(StrEnum):
    LANDSCAPE = "landscape"
    PORTRAIT = "portrait"
    SQUARE = "square"


class DiscoverySearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=500)

    discovery_type: DiscoveryType = DiscoveryType.CREATIVE_REFERENCE

    platforms: list[DiscoveryPlatform] | None = None

    orientation: VideoOrientation | None = None

    page: int = Field(default=1, ge=1)
    per_page: int = Field(default=20, ge=1, le=50)


class DiscoveryVideoSchema(BaseModel):
    platform: DiscoveryPlatform
    discovery_type: DiscoveryType

    external_id: str
    title: str
    description: str | None = None

    video_url: HttpUrl | None = None
    thumbnail_url: HttpUrl | None = None

    creator_name: str | None = None
    creator_url: HttpUrl | None = None

    published_at: datetime | None = None
    duration: float | None = Field(default=None, ge=0)

    width: int | None = Field(default=None, gt=0)
    height: int | None = Field(default=None, gt=0)

    metadata: dict[str, Any] = Field(default_factory=dict)


class DiscoveryProviderResponse(BaseModel):
    platform: DiscoveryPlatform
    results: list[DiscoveryVideoSchema] = Field(default_factory=list)
    total: int | None = None
    page: int = 1
    per_page: int = 20
    has_more: bool = False


class DiscoverySearchResponse(BaseModel):
    query: str
    discovery_type: DiscoveryType

    results: list[DiscoveryVideoSchema] = Field(default_factory=list)

    total: int = 0
    page: int
    per_page: int
    has_more: bool = False

    failed_platforms: list[DiscoveryPlatform] = Field(
        default_factory=list
    )

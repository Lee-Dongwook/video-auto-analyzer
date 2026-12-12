
from functools import lru_cache

from app.core.config import settings
from app.domains.discovery.content.providers.youtube import (
    YouTubeMetadataProvider,
)
from app.domains.discovery.content.schemas import ContentPlatform
from app.domains.discovery.content.service import ContentMetadataService


@lru_cache
def get_content_metadata_service() -> ContentMetadataService:
    providers = {}

    if settings.youtube_api_key:
        providers[ContentPlatform.YOUTUBE] = YouTubeMetadataProvider(
            api_key=settings.youtube_api_key,
        )

    return ContentMetadataService(providers=providers)

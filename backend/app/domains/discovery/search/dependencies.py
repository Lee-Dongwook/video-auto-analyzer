from functools import lru_cache

from app.core.config import settings
from app.domains.discovery.content.dependencies import (
    get_content_metadata_service,
)
from app.domains.discovery.content.resolver import ContentResolver
from app.domains.discovery.search.searxng import SearXNGProvider
from app.domains.discovery.search.service import SearchService


@lru_cache
def get_web_search_provider() -> SearXNGProvider:
    return SearXNGProvider(
        base_url=settings.searxng_base_url,
        timeout=settings.searxng_timeout,
    )


@lru_cache
def get_search_service() -> SearchService:
    return SearchService(
        provider=get_web_search_provider(),
        content_metadata_service=get_content_metadata_service(),
        content_resolver=ContentResolver(),
    )

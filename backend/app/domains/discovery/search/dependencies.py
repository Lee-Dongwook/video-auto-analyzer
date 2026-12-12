from functools import lru_cache

from app.core.config import settings
from app.domains.discovery.search.searxng import SearXNGProvider


@lru_cache
def get_web_search_provider() -> SearXNGProvider:
    return SearXNGProvider(
        base_url=settings.searxng_base_url,
        timeout=settings.searxng_timeout,
    )

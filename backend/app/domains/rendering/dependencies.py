
from functools import lru_cache

from app.domains.rendering.repositories import PostgresRenderRepository
from app.domains.rendering.service import RenderingService
from app.domains.timeline.dependencies import get_timeline_service


@lru_cache
def get_rendering_service() -> RenderingService:
    repository = PostgresRenderRepository()
    timeline_service = get_timeline_service()

    return RenderingService(
        repository=repository,
        timeline_service=timeline_service,
    )

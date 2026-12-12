from functools import lru_cache

from app.domains.timeline.repositories import PostgresTimelineRepository
from app.domains.timeline.service import TimelineService


@lru_cache
def get_timeline_service() -> TimelineService:
    repository = PostgresTimelineRepository()

    return TimelineService(repository=repository)

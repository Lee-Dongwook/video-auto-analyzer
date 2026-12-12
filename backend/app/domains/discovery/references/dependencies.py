
from functools import lru_cache

from app.domains.discovery.references.repositories.postgres import (
    PostgresReferenceVideoRepository,
)
from app.domains.discovery.references.service import (
    ReferenceVideoService,
)


@lru_cache
def get_reference_video_repository() -> PostgresReferenceVideoRepository:
    return PostgresReferenceVideoRepository()


@lru_cache
def get_reference_video_service() -> ReferenceVideoService:
    return ReferenceVideoService(
        repository=get_reference_video_repository(),
    )

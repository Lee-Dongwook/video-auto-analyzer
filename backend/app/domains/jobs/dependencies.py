from functools import lru_cache

from redis import Redis

from app.core.config import settings
from app.domains.jobs.redis_repository import RedisJobRepository
from app.domains.jobs.postgres_repository import (
    PostgresJobRepository,
)
from app.domains.jobs.service import JobService

@lru_cache
def get_redis_client() -> Redis:
    return Redis.from_url(
        settings.celery_broker_url,
        decode_responses=True,
    )

@lru_cache
def get_job_service() -> JobService:
    return JobService(
        repository=PostgresJobRepository(),
    )

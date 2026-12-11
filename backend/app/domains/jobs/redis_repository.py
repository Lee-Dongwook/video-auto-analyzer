import json

from redis import Redis

from app.domains.jobs.repository import JobRepository
from app.domains.jobs.schemas import JobRecord

class RedisJobRepository(JobRepository):
    def __init__(
        self,
        redis_client: Redis,
        key_prefix: str = "jobs",
    ):
        self.redis = redis_client,
        self.key_prefix = key_prefix
    
    def _key(self, job_id: str) -> str:
        return f"{self.key_prefix}:{job_id}"
    
    def save(self, job: JobRecord) -> None:
        payload = job.model_dump(mode="json")

        self.redis.set(
            self._key(job.job_id),
            json.dumps(payload),
        )
    
    def get(self, job_id: str) -> JobRecord | None:
        payload = self.redis.get(self._key(job_id))

        if payload is None:
            return None

        return JobRecord.model_validate_json(payload)
    
    def list(self) -> list[JobRecord]:
        jobs = []

        for key in self.redis.scan_iter(
            match=f"{self.key_prefix}:*"
        ): 
            payload = self.redis.get(key)

            if payload is not None:
                jobs.append(JobRecord.model_validate_json(payload))
        
        return jobs

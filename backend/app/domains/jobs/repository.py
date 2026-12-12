from threading import Lock
from typing import Protocol

from app.domains.jobs.schemas import JobRecord, JobStatus


class JobRepository(Protocol):
    def save(self, job: JobRecord) -> None:
        ...
    
    def get(self, job_id: str) -> JobRecord | None:
        ...
    
    def list(self) -> list[JobRecord]:
        ...
    
    def transition(
        self,
        job_id: str,
        expected_statuses: set[JobStatus],
        updates: dict,
    ) -> JobRecord | None:
        ...

    def update_progress(
        self,
        job_id: str,
        progress: int,
    ) -> JobRecord | None:
        ...
    
    def update_stage(
        self,
        job_id: str,
        current_stage: str,
        message: str,
        progress: int,
    ) -> JobRecord | None:
        ...

class InMemoryJobRepository:
    def __init__(self):
        self._jobs: dict[str, JobRecord] = {}
        self._lock = Lock()
    
    def save(self, job: JobRecord) -> None:
        with self._lock:
            self._jobs[job.job_id] = job.model_copy(deep=True)
    
    def get(self, job_id: str) -> JobRecord | None:
        with self._lock:
            job = self._jobs.get(job_id)

            if job is None:
                return None
            
            return job.model_copy(deep=True)
    
    def list(self) -> list[JobRecord]:
        with self._lock:
            return [
                job.model_copy(deep=True)
                for job in self._jobs.values()
            ]
    
    def transition(
        self,
        job_id: str,
        expected_statuses: set[JobStatus],
        updates: dict,
    ) -> JobRecord | None:
        with self._lock:
            job = self._jobs.get(job_id)

            if job is None:
                return None
            
            if job.status not in expected_statuses:
                return None
            
            updated_job = JobRecord.model_validate(
                job.model_dump() | updates
            )

            self._jobs[job_id] = updated_job

            return updated_job.model_copy(deep=True)
    
    def update_progress(
        self,
        job_id: str,
        progress: int,
    ) -> JobRecord | None:
        with self._lock:
            job = self._jobs.get(job_id)

            if job is None:
                return None
            
            if job.status != JobStatus.RUNNING:
                return None
            
            if progress < job.progress:
                return None
            
            updated_job = JobRecord.model_validate(
                job.model_dump() | {"progress": progress}
            )

            self._jobs[job_id] = updated_job

            return updated_job.model_copy(deep=True)
    
    def update_stage(
        self,
        job_id: str,
        current_stage: str,
        message: str,
        progress: int,
    ) -> JobRecord | None:
        with self._lock:
            job = self._jobs.get(job_id)

            if job is None:
                return None
            
            if job.status != JobStatus.RUNNING:
                return None
            
            if progress < job.progress:
                return None
            
            updated_job = JobRecord(
                **(
                    job.model_dump()
                    | {
                        "current_stage": current_stage,
                        "message": message,
                        "progress": progress,
                    }
                )
            )

            self._jobs[job_id] = updated_job
            return updated_job.model_copy(deep=True)

from datetime import datetime, timezone
from uuid import uuid4

from app.domains.jobs.repository import JobRepository
from app.domains.jobs.schemas import JobRecord, JobStatus, JobType


class JobNotFoundError(LookupError):
    pass

class InvalidJobTransitionError(ValueError):
    pass

class JobService:
    ALLOWED_TRANSITIONS = {
        JobStatus.QUEUED: {
            JobStatus.RUNNING,
            JobStatus.CANCELLED,
        },
        JobStatus.RUNNING: {
            JobStatus.SUCCEEDED,
            JobStatus.FAILED,
            JobStatus.CANCELLED,
        },
        JobStatus.SUCCEEDED: set(),
        JobStatus.FAILED: set(),
        JobStatus.CANCELLED: set(),
    }

    def __init__(self, repository: JobRepository):
        self.repository = repository
    
    def create_job(
        self,
        task_id: str,
        job_type: JobType,
    ) -> JobRecord:
        job = JobRecord(
            job_id=str(uuid4()),
            task_id=task_id,
            job_type=job_type,
        )
        
        self.repository.save(job)
        return job
    
    def get_job(self, job_id: str) -> JobRecord:
        job = self.repository.get(job_id)

        if job is None:
            raise JobNotFoundError(f"Job not found: {job_id}")
        
        return job
    
    def update_status(
        self,
        job_id: str,
        status: JobStatus,
        *,
        progress: int | None = None,
        result: dict | None = None,
        error: str | None = None,
    ) -> JobRecord:
        expected_statuses = {
            current_status
            for current_status, transitions in self.ALLOWED_TRANSITIONS.items()
            if status in transitions
        }

        now = datetime.now(timezone.utc)

        update_data = {
            "status": status,
        }

        if progress is not None:
            update_data["progress"] = progress
        
        if status == JobStatus.RUNNING:
            update_data["started_at"] = now
        
        elif status == JobStatus.SUCCEEDED:
            update_data["progress"] = 100
            update_data["result"] = result
            update_data["error"] = None
            update_data["finished_at"] = now
        
        elif status == JobStatus.FAILED:
            update_data["error"] = error
            update_data["finished_at"] = now

        elif status == JobStatus.CANCELLED:
            update_data["finished_at"] = now
        
        updated_job = self.repository.transition(
            job_id=job_id,
            expected_statuses=expected_statuses,
            updates=update_data,
        )

        if updated_job is not None:
            return updated_job
        
        current_job = self.get_job(job_id)

        raise InvalidJobTransitionError(
            f"Cannot transition job from "
            f"{current_job.status} to {status}."
        )

    def create_job_with_id(
        self,
        job_id: str,
        task_id: str,
        job_type: JobType,
    ) -> JobRecord:
        job = JobRecord(
            job_id=job_id,
            task_id=task_id,
            job_type=job_type,
        )

        self.repository.save(job)
        return job
    
    def list_jobs(self) -> list[JobRecord]:
        return self.repository.list()

    def cancel_job(self, job_id: str) -> JobRecord:
        job = self.get_job(job_id)

        if job.status not in {
            JobStatus.QUEUED,
            JobStatus.RUNNING,
        }:
            raise InvalidJobTransitionError(
                f"Cannot cancel job with status {job.status}."
            )
        
        from app.infrastructure.queue.celery_app import celery_app

        celery_app.control.revoke(
            job.task_id,
            terminate=False,
        )

        return self.update_status(
            job_id,
            JobStatus.CANCELLED,
        )

    def update_progress(
        self,
        job_id: str,
        progress: int,
    ) -> JobRecord:
        if not 0 <= progress <= 100:
            raise ValueError("Progress must be between 0 and 100.")
        
        updated_job = self.repository.update_progress(
            job_id=job_id,
            progress=progress,
        )

        if updated_job is not None:
            return updated_job

        job = self.get_job(job_id)

        if job.status != JobStatus.RUNNING:
            raise InvalidJobTransitionError(
                f"Cannot update progress for job with status {job.status}."
            )

        if progress < job.progress:
            raise InvalidJobTransitionError(
                f"Progress cannot decrease from {job.progress} to {progress}."
            )

        raise InvalidJobTransitionError(
            "Job progress could not be updated."
        )

    def update_stage(
        self,
        job_id: str,
        current_stage: str,
        message: str,
        progress: int,
    ) -> JobRecord:
        if not 0 <= progress <= 100:
            raise ValueError("Progress must be between 0 and 100.")

        if not current_stage.strip():
            raise ValueError("Current stage must not be empty.")

        if not message.strip():
            raise ValueError("Message must not be empty.")

        updated = self.repository.update_stage(
            job_id=job_id,
            current_stage=current_stage,
            message=message,
            progress=progress,
        )

        if updated is not None:
            return updated
        
        job = self.get_job(job_id)

        if job.status != JobStatus.RUNNING:
            raise InvalidJobTransitionError(
                f"Cannot update progress for a job in {job.status.value} state."
            )
        
        if progress < job.progress:
            raise InvalidJobTransitionError(
                "Job progress cannot decrease."
            )
        
        raise InvalidJobTransitionError(
            "Job stage could not be updated."
        )

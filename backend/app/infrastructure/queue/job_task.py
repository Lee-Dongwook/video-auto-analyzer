import logging
from typing import Any

from app.domains.jobs.dependencies import get_job_service
from app.domains.jobs.schemas import JobStatus
from celery import Task
from celery.exceptions import Ignore

logger = logging.getLogger(__name__)

class JobTask(Task):
    abstract = True

    def before_start(
        self,
        task_id: str,
        args: tuple,
        kwargs: dict[str, Any],
    ) -> None:
        job_id = kwargs.get("job_id")
        if not job_id:
            return
        
        job_service = get_job_service()
        job = job_service.get_job(job_id)

        if job.status == JobStatus.QUEUED:
            job_service.update_status(job_id, JobStatus.RUNNING)
        elif job.status == JobStatus.RUNNING:
            return
        
        else:
            raise Ignore()
    
    def on_success(
        self,
        retval: Any,
        task_id: str,
        args: tuple,
        kwargs: dict[str, Any],
    ) -> None:
        job_id = kwargs.get("job_id")

        if not job_id:
            return
        
        get_job_service().update_status(
            job_id,
            JobStatus.SUCCEEDED,
            result=retval,
        )

    
    def on_failure(
        self,
        exc: Exception,
        task_id: str,
        args: tuple,
        kwargs: dict[str, Any],
        einfo: Any,
    ) -> None:
        job_id = kwargs.get("job_id")
        if not job_id:
            return
        
        try:
            get_job_service().update_status(
                job_id,
                JobStatus.FAILED,
                error=str(exc),
            )
        except Exception:
            logger.exception(
                "Failed to update Job Status after Celery task failure: %s",
                job_id,
            )

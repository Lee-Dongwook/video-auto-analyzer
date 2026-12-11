from fastapi import APIRouter, HTTPException, status

from app.domains.jobs.dependencies import get_job_service
from app.domains.jobs.dispatcher import dispatch_demo_job
from app.domains.jobs.schemas import (
    JobCreateResponse,
    JobDetailResponse,
)

router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.post(
    "/demo",
    response_model=JobCreateResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def create_demo_job() -> JobCreateResponse:
    job_id = dispatch_demo_job()

    job = get_job_service().get_job(job_id)

    return JobCreateResponse(
        job_id=job.job_id,
        task_id=job.task_id,
        job_type=job.job_type,
        status=job.status,
    )

@router.get(
    "/{job_id}",
    response_model=JobDetailResponse,
)
def get_job(job_id: str) -> JobDetailResponse:
    try:
        return get_job_service().get_job(job_id)
    except Exception as exc:
        from app.domains.jobs.service import JobNotFoundError

        if isinstance(exc, JobNotFoundError):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job not found.",
            ) from exc

        raise

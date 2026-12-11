from fastapi import APIRouter, status

from app.domains.jobs.dependencies import get_job_service
from app.domains.jobs.dispatcher import dispatch_analysis_job
from app.domains.jobs.schemas import JobCreateResponse

router = APIRouter(prefix="/videos", tags=["Video Analysis"])


@router.post(
    "/{video_id}/analysis",
    response_model=JobCreateResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def create_video_analysis(video_id: str) -> JobCreateResponse:
    job_id = dispatch_analysis_job(video_id)
    job = get_job_service().get_job(job_id)

    return JobCreateResponse(
        job_id=job.job_id,
        task_id=job.task_id,
        job_type=job.job_type,
        status=job.status,
    )

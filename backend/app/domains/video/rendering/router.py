from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from app.domains.jobs.dependencies import get_job_service
from app.domains.jobs.dispatcher import dispatch_rendering_job
from app.domains.jobs.schemas import JobCreateResponse
from app.domains.timeline.dependencies import get_timeline_service
from app.domains.timeline.service import TimelineService
from app.domains.video.rendering.schemas import RenderRequest

router = APIRouter(
    prefix="/rendering",
    tags=["Rendering"],
)

@router.post(
    "",
    response_model=JobCreateResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def create_rendering_job(
    request: RenderRequest,
    timeline_service: TimelineService = Depends(get_timeline_service),
):
    try:
        timeline_id = UUID(request.timeline_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid timeline ID.",
        ) from exc

    try:
        timeline = timeline_service.get_timeline(
            timeline_id
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Timeline not found.",
        ) from exc

    job_id = dispatch_rendering_job(
        timeline=timeline,
        request=request,
    )

    job = get_job_service().get_job(job_id)

    return JobCreateResponse(
        job_id=job.job_id,
        task_id=job.task_id,
        job_type=job.job_type,
        status=job.status,
    )


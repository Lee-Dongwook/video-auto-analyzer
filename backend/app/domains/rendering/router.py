
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from app.domains.rendering.dependencies import get_rendering_service
from app.domains.rendering.schemas import (
    RenderJobSchema,
    RenderRequest,
)
from app.domains.rendering.service import RenderingService


router = APIRouter(
    prefix="/rendering",
    tags=["Rendering"],
)


@router.post(
    "",
    response_model=RenderJobSchema,
    status_code=status.HTTP_201_CREATED,
)
def create_render_job(
    request: RenderRequest,
    service: RenderingService = Depends(get_rendering_service),
):
    try:
        return service.create_render_job(request)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@router.get(
    "/{render_job_id}",
    response_model=RenderJobSchema,
)
def get_render_job(
    render_job_id: UUID,
    service: RenderingService = Depends(get_rendering_service),
):
    try:
        return service.get_render_job(render_job_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@router.get(
    "/projects/{project_id}",
    response_model=list[RenderJobSchema],
)
def list_render_jobs(
    project_id: UUID,
    service: RenderingService = Depends(get_rendering_service),
):
    return service.list_render_jobs(project_id)


@router.post(
    "/{render_job_id}/start",
    response_model=RenderJobSchema,
)
def start_render_job(
    render_job_id: UUID,
    service: RenderingService = Depends(get_rendering_service),
):
    try:
        return service.start_render_job(render_job_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

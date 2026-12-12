from fastapi import APIRouter, Depends, HTTPException, status

from app.domains.discovery.references.dependencies import (
    get_reference_video_service,
)
from app.domains.discovery.references.schemas import (
    ReferenceVideoSchema,
    SaveReferenceRequest,
)
from app.domains.discovery.references.service import (
    ReferenceVideoService,
)

router = APIRouter(
    prefix="/discovery",
    tags=["Discovery - References"],
)


@router.get(
    "/projects/{project_id}/references",
    response_model=list[ReferenceVideoSchema],
)
def get_project_references(
    project_id: str,
    service: ReferenceVideoService = Depends(get_reference_video_service),
) -> list[ReferenceVideoSchema]:
    return service.get_project_references(project_id)


@router.get(
    "/references/{reference_id}",
    response_model=ReferenceVideoSchema,
)
def get_reference(
    reference_id: str,
    service: ReferenceVideoService = Depends(get_reference_video_service),
) -> ReferenceVideoSchema:
    reference = service.get_reference(reference_id)

    if reference is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reference video not found.",
        )

    return reference


@router.delete(
    "/references/{reference_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_reference(
    reference_id: str,
    service: ReferenceVideoService = Depends(get_reference_video_service),
) -> None:
    deleted = service.delete_reference(reference_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reference video not found.",
        )

@router.post(
    "/references",
    response_model=ReferenceVideoSchema,
    status_code=status.HTTP_201_CREATED,
)
def save_reference(
    request: SaveReferenceRequest,
    service: ReferenceVideoService = Depends(get_reference_video_service),
) -> ReferenceVideoSchema:
    if request.content.content_type.value != "creative_reference":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only creative references can be saved.",
        )

    if not request.content.content_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Reference content ID is required.",
        )

    return service.save_reference(
        project_id=request.project_id,
        content=request.content,
        metadata=request.metadata,
    )

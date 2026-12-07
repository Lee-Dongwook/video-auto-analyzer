from app.domains.content.schemas import (
    TitleGenerationRequest,
    TitleGenerationResponse,
)
from app.domains.content.service import ContentService
from fastapi import APIRouter

router = APIRouter(prefix="/content", tags=["Content"])

content_service = ContentService()

@router.post(
    "/titles",
    response_model=TitleGenerationResponse,
)
def generate_titles(
    request: TitleGenerationRequest,
) -> TitleGenerationResponse:
    return content_service.generate_titles(request)

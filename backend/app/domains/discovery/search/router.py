
from fastapi import APIRouter, Depends, HTTPException, status

from app.domains.discovery.search.base import (
    WebSearchRequest,
    WebSearchResponse,
)
from app.domains.discovery.search.dependencies import (
    get_search_service,
)
from app.domains.discovery.search.service import SearchService

router = APIRouter(
    prefix="/discovery/search",
    tags=["Discovery"],
)


@router.post(
    "",
    response_model=WebSearchResponse,
    status_code=status.HTTP_200_OK,
)
async def search_web(
    request: WebSearchRequest,
    service: SearchService = Depends(get_search_service),
) -> WebSearchResponse:
    try:
        return await service.search(request)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="External web search failed.",
        ) from exc

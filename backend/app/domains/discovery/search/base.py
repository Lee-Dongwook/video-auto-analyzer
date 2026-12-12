from datetime import datetime
from typing import Protocol
from pydantic import BaseModel, Field
from app.domains.discovery.content.schemas import ContentMetadata


class WebSearchRequest(BaseModel):
    query: str = Field(min_length=1)
    categories: list[str] = Field(default_factory=lambda: ["general"])
    language: str = "en"
    page: int = Field(default=1, ge=1)
    max_results: int = Field(default=10, ge=1, le=50)

class WebSearchResult(BaseModel):
    title: str
    url: str
    content: str = ""
    engine: str | None = None
    category: str | None = None
    score: float | None = None
    published_at: datetime | None = None
    platform: str | None = None
    content_type: str | None = None
    content_id: str | None = None
    metadata: ContentMetadata | None = None

class WebSearchResponse(BaseModel):
    query: str
    results: list[WebSearchResult] = Field(default_factory=list)
    total: int = 0

class WebSearchProvider(Protocol):
    async def search(
        self,
        request: WebSearchRequest,
    ) -> WebSearchResponse:
        ...

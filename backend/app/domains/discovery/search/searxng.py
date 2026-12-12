from datetime import datetime
from typing import Any

import httpx

from app.domains.discovery.search.base import (
    WebSearchRequest,
    WebSearchResponse,
    WebSearchResult,
)

class SearXNGProvider:
    def __init__(
        self,
        base_url: str,
        timeout: float = 15.0,
    ):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
    
    async def search(
        self,
        request: WebSearchRequest,
    ) -> WebSearchResponse:
        params = {
            "q": request.query,
            "categories": ",".join(request.categories),
            "language": request.language,
            "pageno": request.page,
            "format": "json",
        }

        async with httpx.AsyncClient(
            base_url=self.base_url,
            timeout=self.timeout,
        ) as client:
            response = await client.get(
                "/search",
                params=params,
            )
            response.raise_for_status()
            payload = response.json()

        raw_results = payload.get("results", [])

        results = [
            self._normalize_result(item)
            for item in raw_results[:request.max_results]
        ]

        return WebSearchResponse(
            query=request.query,
            results=results,
            total=len(raw_results),
        )
    
    @staticmethod
    def _normalize_result(
        item: dict[str, Any],
    ) -> WebSearchResult:
        published_at = item.get("publishedDate")

        if isinstance(published_at, str):
            try:
                published_at = datetime.fromisoformat(
                    published_at.replace("Z", "+00:00")
                )
            except ValueError:
                published_at = None
        else:
            published_at = None
        
        return WebSearchResult(
            title=item.get("title", ""),
            url=item.get("url", ""),
            content=item.get("content", ""),
            engine=item.get("engine"),
            category=item.get("category"),
            score=item.get("score"),
            published_at=published_at,
        )


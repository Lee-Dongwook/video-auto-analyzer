import asyncio

from app.domains.discovery.search.base import (
    WebSearchProvider,
    WebSearchRequest,
    WebSearchResponse,
    WebSearchResult,
)
from app.domains.discovery.content.resolver import ContentResolver
from app.domains.discovery.content.service import ContentMetadataService

class SearchService:
    def __init__(
        self,
        provider: WebSearchProvider,
        content_metadata_service: ContentMetadataService,
        content_resolver: ContentResolver | None = None,
    ):
        self.provider = provider
        self.content_metadata_service = content_metadata_service
        self.content_resolver = content_resolver or ContentResolver()

    async def search(
        self,
        request: WebSearchRequest,
    ) -> WebSearchResponse:
        response = await self.provider.search(request)

        results = self._deduplicate_results(response.results)
        results = self._sort_results(results)

        resolved_contents = []

        for result in results:
            resolved = self.content_resolver.resolve(result.url)

            result.platform = resolved.platform.value
            result.content_type = resolved.content_type.value
            result.content_id = resolved.content_id

            resolved_contents.append(resolved)
        
        metadata_results = await asyncio.gather(
            *[
                self.content_metadata_service.get_metadata(content)
                for content in resolved_contents
            ],
            return_exceptions=True,
        )

        for result, metadata in zip(results, metadata_results):
            if isinstance(metadata, Exception):
                continue

            result.metadata = metadata

        return WebSearchResponse(
            query=response.query,
            results=results,
            total=len(results),
        )

    @staticmethod
    def _deduplicate_results(
        results: list[WebSearchResult],
    ) -> list[WebSearchResult]:
        seen_urls: set[str] = set()
        unique_results = []

        for result in results:
            normalized_url = result.url.rstrip("/").lower()

            if not normalized_url or normalized_url in seen_urls:
                continue

            seen_urls.add(normalized_url)
            unique_results.append(result)

        return unique_results

    @staticmethod
    def _sort_results(
        results: list[WebSearchResult],
    ) -> list[WebSearchResult]:
        return sorted(
            results,
            key=lambda result: result.score or 0,
            reverse=True,
        )

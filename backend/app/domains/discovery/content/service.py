
from app.domains.discovery.content.providers.base import (
    ContentMetadataProvider,
)
from app.domains.discovery.content.schemas import (
    ContentMetadata,
    ContentPlatform,
    ResolvedContent,
)


class ContentMetadataService:
    def __init__(
        self,
        providers: dict[ContentPlatform, ContentMetadataProvider],
    ):
        self.providers = providers

    async def get_metadata(
        self,
        content: ResolvedContent,
    ) -> ContentMetadata | None:
        provider = self.providers.get(content.platform)

        if provider is None:
            return None

        return await provider.get_metadata(content)

    async def get_metadata_batch(
        self,
        contents: list[ResolvedContent],
    ) -> list[ContentMetadata]:
        results = await self._fetch_all(contents)
        return [result for result in results if result is not None]

    async def _fetch_all(
        self,
        contents: list[ResolvedContent],
    ) -> list[ContentMetadata | None]:
        import asyncio

        return await asyncio.gather(
            *[self.get_metadata(content) for content in contents]
        )

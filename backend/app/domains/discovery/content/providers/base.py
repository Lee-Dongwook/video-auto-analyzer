
from typing import Protocol

from app.domains.discovery.content.schemas import (
    ContentMetadata,
    ResolvedContent,
)


class ContentMetadataProvider(Protocol):
    async def get_metadata(
        self,
        content: ResolvedContent,
    ) -> ContentMetadata | None:
        ...

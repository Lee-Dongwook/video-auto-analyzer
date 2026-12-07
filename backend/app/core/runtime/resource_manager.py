import asyncio
from contextlib import asynccontextmanager
from typing import AsyncIterator

from app.core.config import settings


class ResourceManager:
    def __init__(self) -> None:
        self.media_semaphore = asyncio.Semaphore(
            settings.max_media_workers
        )

        self.ai_semaphore = asyncio.Semaphore(
            settings.max_ai_workers
        )

        self.llm_semaphore = asyncio.Semaphore(
            settings.max_llm_concurrency
        )
    
    @asynccontextmanager
    async def media_slot(self) -> AsyncIterator[None]:
        async with self.media_semaphore:
            yield

    @asynccontextmanager
    async def ai_slot(self) -> AsyncIterator[None]:
        async with self.ai_semaphore:
            yield

    @asynccontextmanager
    async def llm_slot(self) -> AsyncIterator[None]:
        async with self.llm_semaphore:
            yield


resource_manager = ResourceManager()

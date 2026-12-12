
import re
from datetime import datetime

import httpx

from app.domains.discovery.content.schemas import (
    ContentMetadata,
    ContentPlatform,
    ResolvedContent,
)


class YouTubeMetadataProvider:
    API_URL = "https://www.googleapis.com/youtube/v3/videos"

    def __init__(
        self,
        api_key: str,
        timeout: float = 15.0,
    ):
        self.api_key = api_key
        self.timeout = timeout

    async def get_metadata(
        self,
        content: ResolvedContent,
    ) -> ContentMetadata | None:
        if content.platform != ContentPlatform.YOUTUBE:
            return None

        if not content.content_id:
            return None

        params = {
            "part": "snippet,contentDetails,statistics",
            "id": content.content_id,
            "key": self.api_key,
        }

        async with httpx.AsyncClient(
            timeout=self.timeout,
        ) as client:
            response = await client.get(
                self.API_URL,
                params=params,
            )
            response.raise_for_status()
            payload = response.json()

        items = payload.get("items", [])

        if not items:
            return None

        item = items[0]
        snippet = item.get("snippet", {})
        details = item.get("contentDetails", {})
        statistics = item.get("statistics", {})

        thumbnails = snippet.get("thumbnails", {})
        thumbnail = (
            thumbnails.get("high")
            or thumbnails.get("medium")
            or thumbnails.get("default")
        )

        published_at = snippet.get("publishedAt")

        return ContentMetadata(
            platform=ContentPlatform.YOUTUBE,
            content_id=content.content_id,
            title=snippet.get("title", ""),
            description=snippet.get("description", ""),
            channel_name=snippet.get("channelTitle"),
            thumbnail_url=thumbnail.get("url") if thumbnail else None,
            duration_seconds=self._parse_duration(
                details.get("duration", "")
            ),
            published_at=(
                datetime.fromisoformat(
                    published_at.replace("Z", "+00:00")
                )
                if published_at
                else None
            ),
            view_count=self._parse_integer(
                statistics.get("viewCount")
            ),
            source_url=content.original_url,
        )

    @staticmethod
    def _parse_duration(value: str) -> int | None:
        match = re.fullmatch(
            r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?",
            value,
        )

        if not match:
            return None

        hours, minutes, seconds = (
            int(part or 0)
            for part in match.groups()
        )

        return hours * 3600 + minutes * 60 + seconds

    @staticmethod
    def _parse_integer(value: str | None) -> int | None:
        if value is None:
            return None

        try:
            return int(value)
        except (TypeError, ValueError):
            return None

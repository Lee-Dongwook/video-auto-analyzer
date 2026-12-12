
from urllib.parse import parse_qs, urlparse

from app.domains.discovery.content.schemas import (
    ContentPlatform,
    ContentType,
    ResolvedContent,
)


class ContentResolver:
    PLATFORM_DOMAINS = {
        ContentPlatform.YOUTUBE: {
            "youtube.com",
            "www.youtube.com",
            "m.youtube.com",
            "youtu.be",
        },
        ContentPlatform.TIKTOK: {
            "tiktok.com",
            "www.tiktok.com",
        },
        ContentPlatform.INSTAGRAM: {
            "instagram.com",
            "www.instagram.com",
        },
        ContentPlatform.VIMEO: {
            "vimeo.com",
            "www.vimeo.com",
        },
        ContentPlatform.PEXELS: {
            "pexels.com",
            "www.pexels.com",
        },
        ContentPlatform.PIXABAY: {
            "pixabay.com",
            "www.pixabay.com",
        },
    }

    def resolve(self, url: str) -> ResolvedContent:
        parsed = urlparse(url)
        hostname = (parsed.hostname or "").lower()
        path = parsed.path.strip("/")

        platform = self._identify_platform(hostname)
        content_type = self._identify_content_type(platform)
        content_id = self._extract_content_id(
            platform,
            path,
            parsed.query,
        )

        return ResolvedContent(
            platform=platform,
            content_type=content_type,
            content_id=content_id,
            original_url=url,
        )

    def _identify_platform(self, hostname: str) -> ContentPlatform:
        for platform, domains in self.PLATFORM_DOMAINS.items():
            if hostname in domains or any(
                hostname.endswith(f".{domain}")
                for domain in domains
            ):
                return platform

        return ContentPlatform.UNKNOWN

    @staticmethod
    def _identify_content_type(
        platform: ContentPlatform,
    ) -> ContentType:
        if platform in {
            ContentPlatform.PEXELS,
            ContentPlatform.PIXABAY,
        }:
            return ContentType.STOCK_FOOTAGE

        if platform in {
            ContentPlatform.YOUTUBE,
            ContentPlatform.TIKTOK,
            ContentPlatform.INSTAGRAM,
            ContentPlatform.VIMEO,
        }:
            return ContentType.CREATIVE_REFERENCE

        return ContentType.UNKNOWN

    @staticmethod
    def _extract_content_id(
        platform: ContentPlatform,
        path: str,
        query: str,
    ) -> str | None:
        parts = path.split("/") if path else []
        query_params = parse_qs(query)

        if platform == ContentPlatform.YOUTUBE:
            if parts and parts[0] == "watch":
                return query_params.get("v", [None])[0]

            if parts and parts[0] in {"shorts", "embed", "live"}:
                return parts[1] if len(parts) > 1 else None

            if parts and len(parts) == 1:
                return parts[0]  # youtu.be/{video_id}

        if platform == ContentPlatform.TIKTOK:
            for part in parts:
                if part.startswith("v"):
                    return part[1:]
            return None

        if platform == ContentPlatform.INSTAGRAM:
            if len(parts) >= 2 and parts[0] in {
                "reel",
                "reels",
                "p",
                "tv",
            }:
                return parts[1]

        if platform == ContentPlatform.VIMEO:
            if parts and parts[0].isdigit():
                return parts[0]

        return None

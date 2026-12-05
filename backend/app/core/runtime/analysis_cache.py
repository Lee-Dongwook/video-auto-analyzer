import hashlib
import json
from pathlib import Path
from typing import Any

from app.core.config import settings


class AnalysisCache:
    def __init__(self, cache_dir: Path) -> None:
        self.cache_dir = cache_dir

    def create_cache_key(
        self,
        video_path: Path,
        stage: str,
        version: str = "v1",
    ) -> str:
        file_hash = hashlib.sha256()

        with video_path.open("rb") as file:
            for chunk in iter(
                lambda: file.read(1024 * 1024),
                b"",
            ):
                file_hash.update(chunk)

        key_data = {
            "video_hash": file_hash.hexdigest(),
            "stage": stage,
            "version": version,
        }

        return hashlib.sha256(
            json.dumps(
                key_data,
                sort_keys=True,
            ).encode()
        ).hexdigest()

    def get(self, key: str) -> dict[str, Any] | None:
        if not settings.enable_analysis_cache:
            return None

        cache_path = self.cache_dir / f"{key}.json"

        if not cache_path.exists():
            return None

        with cache_path.open(encoding="utf-8") as file:
            return json.load(file)

    def set(
        self,
        key: str,
        data: dict[str, Any],
    ) -> None:
        if not settings.enable_analysis_cache:
            return

        self.cache_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        cache_path = self.cache_dir / f"{key}.json"

        with cache_path.open("w", encoding="utf-8") as file:
            json.dump(
                data,
                file,
                ensure_ascii=False,
                indent=2,
            )

import hashlib
import json
import tempfile
from functools import lru_cache
from pathlib import Path
from typing import Any

from app.core.config import settings


@lru_cache(maxsize=256)
def _file_sha256(path: str, size: int, mtime_ns: int) -> str:
    # size/mtime_ns are part of the key: a rewritten file is re-hashed
    file_hash = hashlib.sha256()

    with open(path, "rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            file_hash.update(chunk)

    return file_hash.hexdigest()


class AnalysisCache:
    def __init__(self, cache_dir: Path) -> None:
        self.cache_dir = cache_dir

    def create_cache_key(
        self,
        video_path: Path,
        stage: str,
        version: str = "v1",
    ) -> str:
        stat = video_path.stat()

        key_data = {
            "video_hash": _file_sha256(
                str(video_path),
                stat.st_size,
                stat.st_mtime_ns,
            ),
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
        
        try:
            with cache_path.open(encoding="utf-8") as file:
                data = json.load(file)
            
            if not isinstance(data, dict):
                return None
            
            return data
        
        except (json.JSONDecodeError, OSError):
            return None           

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
        temp_path = None

        try:
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=self.cache_dir, suffix=".tmp", delete=False
            ) as file:
                temp_path = Path(file.name)
                json.dump(
                    data,
                    file,
                    ensure_ascii=False,
                    indent=2,
                )
                file.flush()

            temp_path.replace(cache_path)

        finally:
            if temp_path is not None and temp_path.exists():
                temp_path.unlink()

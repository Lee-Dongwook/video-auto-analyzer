from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI Video Platform"
    app_env: str = "development"
    debug: bool = True

    llm_provider: str = "ollama"
    llm_model: str = "qwen2.5-coder:7b"
    vision_model: str = "qwen2.5vl:3b"
    ollama_base_url: str = "http://localhost:11434"

    execution_profile: Literal["local", "server"] = "local"
    max_media_workers: int = 1
    max_ai_workers: int = 1
    max_llm_concurrency: int = 1
    ffmpeg_threads: int = 2
    enable_analysis_cache: bool = True

    # Resource gate: wait before heavy work while the machine is saturated.
    min_free_memory_mb: int = 2048
    max_cpu_percent: float = 90.0
    resource_wait_timeout: float = 120.0

    whisper_model_size: str = "base"
    whisper_beam_size: int = 1
    whisper_cpu_threads: int = 4

    # Short keep_alive unloads the vision model before the LLM loads.
    ollama_keep_alive: str = "30s"
    ollama_num_ctx: int | None = None

    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/1"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    max_video_size: int = 500 * 1024 * 1024
    allowed_video_extensions: list[str] = [
        "mp4",
        "mov",
        "webm",
    ]
    checkpoint_db_path: str = "storage/checkpoints.sqlite"
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/ai_video"
    searxng_base_url: str = "http://localhost:8080"
    searxng_timeout: float = 15.0
    youtube_api_key: str = ""

@lru_cache
def get_settings() -> Settings:
    return Settings()

settings = get_settings()

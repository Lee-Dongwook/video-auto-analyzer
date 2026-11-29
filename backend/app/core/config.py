from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "AI Video Platform"
    app_env: str = "development"
    debug: bool = True

    llm_provider: str = "ollama"
    llm_model: str = "qwen2.5-coder:7b"
    vision_model: str = "qwen2.5vl:3b"
    ollama_base_url: str = "http://localhost:11434"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

@lru_cache
def get_settings() -> Settings:
    return Settings()

settings = get_settings()

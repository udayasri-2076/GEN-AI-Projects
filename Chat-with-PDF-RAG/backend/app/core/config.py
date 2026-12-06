from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All configuration comes from environment variables (or a .env file)."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Storage
    database_url: str = "sqlite:///./data/app.db"
    data_dir: str = "./data"

    # Auth
    secret_key: str = "dev-secret-change-me"
    access_token_minutes: int = 60 * 24

    # External services
    google_api_key: str | None = None
    groq_api_key: str | None = None
    groq_model: str = "openai/gpt-oss-120b"
    embedding_provider: str = "gemini"  # "gemini" or "hash" (offline, for dev/tests)
    embedding_model: str = "models/gemini-embedding-001"

    # RAG tuning
    chunk_size: int = 900
    chunk_overlap: int = 150
    top_k: int = 5
    max_distance: float | None = None  # drop chunks farther than this (L2); None = off
    max_history_messages: int = 6

    # API
    max_upload_mb: int = 20
    cors_origins: str = "http://localhost:5173"
    log_level: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    return Settings()

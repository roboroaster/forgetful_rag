"""
Application configuration loaded from environment variables.
All tuneable parameters live here as the single source of truth.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Centralised settings — reads from .env or environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ── App ────────────────────────────────────────────────
    APP_ENV: str = "development"
    LOG_LEVEL: str = "info"
    MAX_UPLOAD_SIZE_MB: int = 50
    UPLOAD_DIR: str = "./uploads"

    # ── Provider Selection ─────────────────────────────────
    LLM_PROVIDER: str = "google"  # "openai" or "google"
    EMBEDDING_PROVIDER: str = "local"  # "local", "google", or "openai"

    # ── OpenAI ─────────────────────────────────────────────
    OPENAI_API_KEY: str = ""

    # ── Google AI Studio (Gemini) ──────────────────────────
    GOOGLE_API_KEY: str = ""
    GOOGLE_LLM_MODEL_NAME: str = "gemini-2.0-flash"
    GOOGLE_EMBEDDING_MODEL_NAME: str = "models/text-embedding-004"

    # ── Langfuse ───────────────────────────────────────────
    LANGFUSE_PUBLIC_KEY: str = ""
    LANGFUSE_SECRET_KEY: str = ""
    LANGFUSE_HOST: str = "https://cloud.langfuse.com"

    # ── ChromaDB ───────────────────────────────────────────
    CHROMA_PERSIST_DIR: str = "./chroma_data"
    CHROMA_COLLECTION_NAME: str = "forgetful_rag"

    # ── Models ─────────────────────────────────────────────
    LLM_MODEL_NAME: str = "gpt-4o-mini"
    EMBEDDING_MODEL_NAME: str = "text-embedding-3-small"
    LOCAL_EMBEDDING_MODEL_NAME: str = "sentence-transformers/all-MiniLM-L6-v2"

    # ── Decay Parameters ───────────────────────────────────
    DECAY_HALF_LIFE_DAYS: float = 30.0
    ALPHA_SIMILARITY: float = 0.50
    BETA_FRESHNESS: float = 0.35
    GAMMA_POPULARITY: float = 0.15

    # ── Retrieval ──────────────────────────────────────────
    K_FETCH: int = 20
    K_FINAL: int = 5

    # ── Chunking ───────────────────────────────────────────
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200


@lru_cache
def get_settings() -> Settings:
    """Cached settings singleton — parsed once per process."""
    return Settings()

"""
Forgetful RAG — FastAPI application entry point.

Creates the app, registers middleware, includes routers,
and wires up startup/shutdown lifecycle hooks.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import router as v1_router
from app.core.config import get_settings
from app.core.logging import setup_logging
from app.db.chroma import get_collection
from app.observability.langfuse import flush_langfuse

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown lifecycle manager."""
    # ── Startup ────────────────────────────────────────
    setup_logging()
    settings = get_settings()
    logger.info("Starting Forgetful RAG (env=%s)", settings.APP_ENV)

    # Validate provider configuration
    provider = settings.LLM_PROVIDER.lower().strip()
    if provider == "openai" and not settings.OPENAI_API_KEY:
        raise RuntimeError(
            "LLM_PROVIDER is 'openai' but OPENAI_API_KEY is not set. "
            "Please set it in your .env file."
        )
    if provider == "google" and not settings.GOOGLE_API_KEY:
        raise RuntimeError(
            "LLM_PROVIDER is 'google' but GOOGLE_API_KEY is not set. "
            "Please set it in your .env file."
        )
    logger.info("LLM provider: %s", provider)

    # Eagerly initialise ChromaDB so errors surface immediately
    collection = get_collection()
    logger.info(
        "ChromaDB ready: collection='%s', documents=%d",
        collection.name,
        collection.count(),
    )

    yield

    # ── Shutdown ───────────────────────────────────────
    flush_langfuse()
    logger.info("Forgetful RAG shut down cleanly.")


def create_app() -> FastAPI:
    """Application factory."""
    settings = get_settings()

    app = FastAPI(
        title="Forgetful RAG",
        description=(
            "Internal knowledge-base API with time-decay retrieval. "
            "Documents lose relevance weighting if not queried frequently."
        ),
        version="0.1.0",
        lifespan=lifespan,
    )

    # ── CORS ───────────────────────────────────────────
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Routers ────────────────────────────────────────
    app.include_router(v1_router)

    return app


# Module-level app instance used by `uvicorn app.main:app`
app = create_app()

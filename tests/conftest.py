"""
Shared test fixtures for Forgetful RAG tests.

Uses an ephemeral in-memory ChromaDB client to isolate tests
from the production persistent store.
"""

from __future__ import annotations

import os

import chromadb
import pytest
from unittest.mock import patch

from app.core.config import Settings


@pytest.fixture(autouse=True)
def _set_test_env(monkeypatch):
    """Ensure we never hit real APIs during tests."""
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test-fake-key")
    monkeypatch.setenv("GOOGLE_API_KEY", "test-google-fake-key")
    monkeypatch.setenv("LANGFUSE_PUBLIC_KEY", "pk-test")
    monkeypatch.setenv("LANGFUSE_SECRET_KEY", "sk-test")
    monkeypatch.setenv("LANGFUSE_HOST", "http://localhost:3000")
    monkeypatch.setenv("CHROMA_PERSIST_DIR", "/tmp/forgetful_rag_test_chroma")
    monkeypatch.setenv("CHROMA_COLLECTION_NAME", "test_collection")

    # Clear the settings cache so each test picks up monkeypatched env
    from app.core.config import get_settings
    get_settings.cache_clear()

    yield

    get_settings.cache_clear()


@pytest.fixture
def test_settings() -> Settings:
    """Return a Settings instance with test overrides."""
    from app.core.config import get_settings
    return get_settings()


@pytest.fixture
def ephemeral_collection():
    """
    Provide a fresh, in-memory ChromaDB collection for each test.

    Patches get_collection at EVERY import site so all service code
    uses this ephemeral collection instead of the persistent one.
    """
    client = chromadb.Client()  # in-memory, no persistence
    collection = client.get_or_create_collection(
        name="test_collection",
        metadata={"hnsw:space": "cosine"},
    )

    # Patch everywhere get_collection is imported
    patches = [
        patch("app.db.chroma.get_collection", return_value=collection),
        patch("app.services.ingestion.get_collection", return_value=collection),
        patch("app.services.retrieval.get_collection", return_value=collection),
        patch("app.services.decay.get_collection", return_value=collection),
        patch("app.api.v1.endpoints.health.get_collection", return_value=collection),
    ]

    for p in patches:
        p.start()

    yield collection

    for p in patches:
        p.stop()

    # Cleanup
    try:
        client.delete_collection("test_collection")
    except Exception:
        pass

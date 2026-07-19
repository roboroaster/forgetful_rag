"""
ChromaDB client singleton and collection helpers.

Uses persistent local storage by default. The client and collection are
created lazily on first access and reused for the lifetime of the process.
"""

from __future__ import annotations

import logging

import chromadb
from chromadb.api.models.Collection import Collection
from chromadb.utils.embedding_functions import ChromaLangchainEmbeddingFunction

from app.core.config import get_settings
from app.services.llm_factory import get_embedding_function

logger = logging.getLogger(__name__)

_client: chromadb.ClientAPI | None = None
_collection: Collection | None = None


def get_chroma_client() -> chromadb.ClientAPI:
    """Return the singleton ChromaDB PersistentClient."""
    global _client
    if _client is None:
        settings = get_settings()
        _client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)
        logger.info("ChromaDB PersistentClient initialised at %s", settings.CHROMA_PERSIST_DIR)
    return _client


from chromadb.api.types import EmbeddingFunction, Documents, Embeddings

class LangchainEmbeddingAdapter(EmbeddingFunction):
    """Adapts LangChain's Embeddings interface to Chroma's EmbeddingFunction."""
    def __init__(self, lc_embeddings):
        self.lc_embeddings = lc_embeddings

    def __call__(self, input: Documents) -> Embeddings:
        return self.lc_embeddings.embed_documents(list(input))

def get_collection() -> Collection:
    """Return (or create) the default collection for Forgetful RAG."""
    global _collection
    if _collection is None:
        settings = get_settings()
        client = get_chroma_client()

        # Use the provider-aware embedding function wrapped in our custom adapter
        embedding_fn = LangchainEmbeddingAdapter(get_embedding_function())

        _collection = client.get_or_create_collection(
            name=settings.CHROMA_COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
            embedding_function=embedding_fn,
        )
        logger.info(
            "ChromaDB collection '%s' ready (%d documents)",
            settings.CHROMA_COLLECTION_NAME,
            _collection.count(),
        )
    return _collection


def reset_collection_cache() -> None:
    """Clear cached references — useful in tests."""
    global _client, _collection
    _client = None
    _collection = None

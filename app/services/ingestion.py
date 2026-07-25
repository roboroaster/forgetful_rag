"""
Ingestion service — handles chunking, embedding, and metadata stamping.

Responsibilities:
1. Split incoming document text into chunks.
2. Generate a stable doc_id (SHA-256 of full content).
3. Deduplicate chunks by content_hash.
4. Store chunks in ChromaDB with the full metadata schema.
"""

from __future__ import annotations

import logging
import time

from langfuse import observe

from app.core.config import get_settings
from app.db.chroma import get_collection
from app.schemas.ingest import IngestChunkInfo, IngestResponse
from app.utils.text import content_hash, split_text

logger = logging.getLogger(__name__)


@observe(name="ingest-document")
def ingest_document(content: str, source: str, file_size: int = 0, local_path: str = "") -> IngestResponse:
    """
    Chunk, embed, and store a document in ChromaDB.

    Returns an IngestResponse summarising what was stored.
    """
    settings = get_settings()
    collection = get_collection()
    now = time.time()

    # Stable document-level identifier
    doc_id = content_hash(content)

    # Split into chunks
    chunks = split_text(content)
    logger.info("Document '%s' (doc_id=%s) split into %d chunks", source, doc_id[:12], len(chunks))

    ids: list[str] = []
    documents: list[str] = []
    metadatas: list[dict] = []
    chunk_infos: list[IngestChunkInfo] = []

    for idx, chunk_text in enumerate(chunks):
        chunk_id = f"{doc_id}_{idx}"
        c_hash = content_hash(chunk_text)

        # Check for duplicate chunk (same content already exists)
        existing = collection.get(ids=[chunk_id])
        if existing and existing["ids"]:
            logger.debug("Chunk %s already exists — skipping", chunk_id)
            chunk_infos.append(
                IngestChunkInfo(
                    chunk_id=chunk_id,
                    chunk_index=idx,
                    content_preview=chunk_text[:120],
                )
            )
            continue

        ids.append(chunk_id)
        documents.append(chunk_text)
        metadatas.append(
            {
                "doc_id": doc_id,
                "chunk_index": idx,
                "source": source,
                "created_at": now,
                "last_accessed": now,
                "access_count": 0,
                "content_hash": c_hash,
                "is_enabled": True,
                "file_size": file_size,
                "local_path": local_path,
            }
        )
        chunk_infos.append(
            IngestChunkInfo(
                chunk_id=chunk_id,
                chunk_index=idx,
                content_preview=chunk_text[:120],
            )
        )

    # Batch upsert new chunks to respect Chroma/SQLite limits
    if ids:
        batch_size = 4000
        for i in range(0, len(ids), batch_size):
            collection.add(
                ids=ids[i : i + batch_size],
                documents=documents[i : i + batch_size],
                metadatas=metadatas[i : i + batch_size],
            )
        logger.info("Stored %d new chunks for doc_id=%s", len(ids), doc_id[:12])

    return IngestResponse(
        doc_id=doc_id,
        source=source,
        total_chunks=len(chunks),
        chunks=chunk_infos,
    )

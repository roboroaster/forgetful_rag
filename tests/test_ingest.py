"""Tests for the ingestion service."""

from __future__ import annotations

from unittest.mock import patch

import pytest

from app.services.ingestion import ingest_document


class TestIngestion:
    """Test document ingestion pipeline."""

    def test_ingest_creates_chunks(self, ephemeral_collection):
        """Ingesting a document should create chunks in ChromaDB."""
        content = "This is sentence one. " * 50 + "\n\n" + "This is sentence two. " * 50
        result = ingest_document(content=content, source="test_doc.txt")

        assert result.doc_id  # should be a non-empty SHA-256
        assert result.total_chunks >= 1
        assert result.source == "test_doc.txt"
        assert len(result.chunks) == result.total_chunks

        # Verify chunks are actually in ChromaDB
        assert ephemeral_collection.count() == result.total_chunks

    def test_ingest_metadata_schema(self, ephemeral_collection):
        """Each stored chunk must have the full metadata schema."""
        content = "A short document for metadata testing."
        ingest_document(content=content, source="meta_test.md")

        all_data = ephemeral_collection.get(include=["metadatas"])
        assert len(all_data["ids"]) >= 1

        meta = all_data["metadatas"][0]
        required_keys = {
            "doc_id", "chunk_index", "source",
            "created_at", "last_accessed", "access_count", "content_hash",
        }
        assert required_keys.issubset(set(meta.keys())), (
            f"Missing metadata keys: {required_keys - set(meta.keys())}"
        )
        assert meta["access_count"] == 0
        assert meta["source"] == "meta_test.md"
        assert isinstance(meta["created_at"], float)

    def test_ingest_deduplication(self, ephemeral_collection):
        """Re-ingesting the same content should not create duplicate chunks."""
        content = "Duplicate content test document."
        result1 = ingest_document(content=content, source="dup.txt")
        result2 = ingest_document(content=content, source="dup.txt")

        assert result1.doc_id == result2.doc_id
        # ChromaDB should still have the same number of chunks
        assert ephemeral_collection.count() == result1.total_chunks

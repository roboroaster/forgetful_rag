"""Tests for the decay maintenance service."""

from __future__ import annotations

import time
from unittest.mock import patch

import pytest

from app.services.decay import run_decay_maintenance


class TestDecayMaintenance:
    """Verify stale document cleanup logic."""

    def test_empty_collection(self, ephemeral_collection):
        """Maintenance on an empty collection should report zeros."""
        result = run_decay_maintenance(max_stale_days=30)
        assert result["total"] == 0
        assert result["stale"] == 0
        assert result["removed"] == 0

    def test_removes_stale_documents(self, ephemeral_collection):
        """Documents older than max_stale_days should be removed."""
        now = time.time()
        old_time = now - (60 * 86_400)  # 60 days ago

        # Add a stale document
        ephemeral_collection.add(
            ids=["stale_1"],
            documents=["Old document content"],
            metadatas=[{
                "doc_id": "test",
                "chunk_index": 0,
                "source": "old.txt",
                "created_at": old_time,
                "last_accessed": old_time,
                "access_count": 0,
                "content_hash": "abc123",
            }],
        )

        # Add a fresh document
        ephemeral_collection.add(
            ids=["fresh_1"],
            documents=["Fresh document content"],
            metadatas=[{
                "doc_id": "test2",
                "chunk_index": 0,
                "source": "fresh.txt",
                "created_at": now,
                "last_accessed": now,
                "access_count": 5,
                "content_hash": "def456",
            }],
        )

        assert ephemeral_collection.count() == 2

        # Run maintenance with a 30-day threshold
        result = run_decay_maintenance(max_stale_days=30)

        assert result["stale"] == 1
        assert result["removed"] == 1
        assert ephemeral_collection.count() == 1

        # Verify the fresh document survived
        remaining = ephemeral_collection.get(ids=["fresh_1"])
        assert len(remaining["ids"]) == 1

    def test_keeps_recently_accessed(self, ephemeral_collection):
        """Documents accessed within the threshold should be kept."""
        now = time.time()

        ephemeral_collection.add(
            ids=["recent_1"],
            documents=["Recently accessed content"],
            metadatas=[{
                "doc_id": "recent",
                "chunk_index": 0,
                "source": "recent.txt",
                "created_at": now - (100 * 86_400),  # created long ago
                "last_accessed": now - (5 * 86_400),  # but accessed 5 days ago
                "access_count": 10,
                "content_hash": "ghi789",
            }],
        )

        result = run_decay_maintenance(max_stale_days=30)
        assert result["stale"] == 0
        assert result["removed"] == 0
        assert ephemeral_collection.count() == 1

from __future__ import annotations

"""
Decay maintenance service — optional background task to penalise stale documents.

This service can be invoked:
  - As a FastAPI BackgroundTask after each query.
  - Via a scheduled cron job (e.g., daily).
  - Manually via a maintenance endpoint.

Strategy:
  Scan all documents whose last_accessed is older than a threshold.
  These documents aren't directly penalised in storage — the reranking
  algorithm already handles decay at query time. However, this service
  can optionally *hard-expire* documents that haven't been accessed
  beyond a maximum age (e.g., 365 days), removing them from the
  collection to keep the index lean.
"""

import logging
import time

from langfuse import observe

from app.core.config import get_settings
from app.db.chroma import get_collection

logger = logging.getLogger(__name__)

# Maximum age (in days) before a chunk is considered for hard expiry
MAX_STALE_DAYS = 365


@observe(name="decay-maintenance")
def run_decay_maintenance(max_stale_days: float | None = None) -> dict:
    """
    Scan the collection for stale chunks and optionally remove them.

    Returns a summary dict with counts of scanned, stale, and removed chunks.
    """
    settings = get_settings()
    collection = get_collection()
    stale_threshold = max_stale_days or MAX_STALE_DAYS

    cutoff = time.time() - (stale_threshold * 86_400)
    total = collection.count()

    if total == 0:
        logger.info("Collection is empty — nothing to maintain.")
        return {"total": 0, "stale": 0, "removed": 0}

    # Fetch all chunks with last_accessed before the cutoff
    # ChromaDB requires a where filter for metadata queries
    stale_results = collection.get(
        where={"last_accessed": {"$lt": cutoff}},
        include=["metadatas"],
    )

    stale_ids = stale_results["ids"] if stale_results["ids"] else []
    stale_count = len(stale_ids)

    removed = 0
    if stale_ids:
        collection.delete(ids=stale_ids)
        removed = stale_count
        logger.info(
            "Decay maintenance: removed %d stale chunks (older than %d days)",
            removed,
            int(stale_threshold),
        )
    else:
        logger.info("Decay maintenance: no stale chunks found (threshold: %d days)", int(stale_threshold))

    return {
        "total": total,
        "stale": stale_count,
        "removed": removed,
        "cutoff_timestamp": cutoff,
        "threshold_days": stale_threshold,
    }

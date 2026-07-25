"""
Retrieval service — vector search + time-decay reranking.

Two-pass strategy:
  Pass 1: Broad cosine-similarity fetch from ChromaDB (k_fetch candidates).
  Pass 2: Application-side reranking using the composite decay formula,
           then return the top k_final results.
"""

from __future__ import annotations

import logging
import math
import time

from langfuse import Langfuse, observe

from app.core.config import Settings, get_settings
from app.db.chroma import get_collection
from app.schemas.query import RetrievedChunk

logger = logging.getLogger(__name__)


# ── Scoring functions ──────────────────────────────────────────────────────


def freshness_score(last_accessed: float, half_life_days: float) -> float:
    """
    Exponential decay based on time since last access.

    freshness(d) = exp(-λ · Δt)
    where λ = ln(2) / half_life_days, Δt in days.
    """
    days_since = (time.time() - last_accessed) / 86_400.0
    if days_since < 0:
        days_since = 0.0  # guard against clock skew
    decay_rate = math.log(2) / half_life_days
    return math.exp(-decay_rate * days_since)


def popularity_score(access_count: int, max_count: int) -> float:
    """
    Log-normalised popularity within the current retrieval batch.

    popularity(d) = log(1 + access_count) / log(1 + max_count)
    """
    if max_count <= 0:
        return 0.0
    return math.log(1 + access_count) / math.log(1 + max_count)


# ── Reranking ──────────────────────────────────────────────────────────────


def _build_chunk(
    chunk_id: str,
    document: str,
    metadata: dict,
    distance: float,
    settings: Settings,
    max_access: int,
) -> RetrievedChunk:
    """Construct a RetrievedChunk with all decay-adjusted scores."""
    # ChromaDB returns *distance* for cosine space: distance = 1 - similarity
    sim = 1.0 - distance

    fresh = freshness_score(
        last_accessed=metadata.get("last_accessed", metadata.get("created_at", 0.0)),
        half_life_days=settings.DECAY_HALF_LIFE_DAYS,
    )

    pop = popularity_score(
        access_count=int(metadata.get("access_count", 0)),
        max_count=max_access,
    )

    final = (
        settings.ALPHA_SIMILARITY * sim
        + settings.BETA_FRESHNESS * fresh
        + settings.GAMMA_POPULARITY * pop
    )

    return RetrievedChunk(
        chunk_id=chunk_id,
        content=document,
        source=metadata.get("source", "unknown"),
        similarity_score=round(sim, 6),
        freshness_score=round(fresh, 6),
        popularity_score=round(pop, 6),
        final_score=round(final, 6),
        access_count=int(metadata.get("access_count", 0)),
        last_accessed=metadata.get("last_accessed", 0.0),
    )


@observe(name="retrieve-and-rerank")
def retrieve_and_rerank(question: str, k_final_override: int | None = None) -> list[RetrievedChunk]:
    """
    Perform time-decay-aware retrieval:
      1. Fetch k_fetch candidates by cosine similarity.
      2. Score each candidate with the composite formula.
      3. Return top k_final, sorted by final_score descending.
      4. Update access metadata on the selected chunks.
    """
    settings = get_settings()
    collection = get_collection()
    k_final = k_final_override or settings.K_FINAL

    # Pass 1: broad vector search
    results = collection.query(
        query_texts=[question],
        n_results=settings.K_FETCH,
        include=["documents", "metadatas", "distances"],
        where={"is_enabled": True},
    )

    ids = results["ids"][0] if results["ids"] else []
    documents = results["documents"][0] if results["documents"] else []
    metadatas = results["metadatas"][0] if results["metadatas"] else []
    distances = results["distances"][0] if results["distances"] else []

    if not ids:
        logger.warning("No candidates found for query: %s", question[:80])
        return []

    # Determine max access_count in this batch for normalisation
    max_access = max((int(m.get("access_count", 0)) for m in metadatas), default=0)

    # Pass 2: build scored chunks
    scored_chunks = [
        _build_chunk(cid, doc, meta, dist, settings, max_access)
        for cid, doc, meta, dist in zip(ids, documents, metadatas, distances)
    ]

    # Sort by final_score descending, take top k_final
    scored_chunks.sort(key=lambda c: c.final_score, reverse=True)
    selected = scored_chunks[:k_final]

    # Log retrieval metrics to Langfuse
    try:
        lf = Langfuse()
        lf.update_current_span(
            metadata={
                "candidates_fetched": len(ids),
                "candidates_returned": len(selected),
                "top_final_score": selected[0].final_score if selected else None,
                "top_similarity": selected[0].similarity_score if selected else None,
                "top_freshness": selected[0].freshness_score if selected else None,
            }
        )
    except Exception:
        logger.debug("Langfuse span update skipped (no active trace)")

    # Update access metadata for selected chunks
    _update_access_metadata([c.chunk_id for c in selected], metadatas, ids)

    logger.info(
        "Retrieved %d → reranked to %d chunks (top score: %.4f)",
        len(ids),
        len(selected),
        selected[0].final_score if selected else 0.0,
    )

    return selected


def _update_access_metadata(
    selected_ids: list[str],
    all_metadatas: list[dict],
    all_ids: list[str],
) -> None:
    """Bump last_accessed and access_count for the selected chunks."""
    collection = get_collection()
    now = time.time()

    # Build a quick lookup
    meta_lookup = dict(zip(all_ids, all_metadatas))

    update_ids = []
    update_metadatas = []

    for cid in selected_ids:
        if cid in meta_lookup:
            old_meta = meta_lookup[cid]
            update_ids.append(cid)
            update_metadatas.append(
                {
                    **old_meta,
                    "last_accessed": now,
                    "access_count": int(old_meta.get("access_count", 0)) + 1,
                }
            )

    if update_ids:
        collection.update(ids=update_ids, metadatas=update_metadatas)
        logger.debug("Updated access metadata for %d chunks", len(update_ids))

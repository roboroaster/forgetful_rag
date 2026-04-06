from __future__ import annotations

"""Pydantic models for the /query endpoint."""

from typing import List, Optional

from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    """Payload for querying the knowledge base."""

    question: str = Field(
        ...,
        min_length=1,
        description="The natural-language question to answer.",
    )
    k_final: Optional[int] = Field(
        default=None,
        ge=1,
        le=50,
        description="Override: number of chunks to pass to the LLM. Defaults to server setting.",
    )


class RetrievedChunk(BaseModel):
    """A single chunk returned from retrieval, including decay-adjusted scoring."""

    chunk_id: str
    content: str
    source: str
    similarity_score: float = Field(..., description="Raw cosine similarity from ChromaDB.")
    freshness_score: float = Field(..., description="Exponential decay score based on last access.")
    popularity_score: float = Field(..., description="Log-normalised access count score.")
    final_score: float = Field(..., description="Weighted composite score used for ranking.")
    access_count: int
    last_accessed: float


class QueryResponse(BaseModel):
    """Response returned from the RAG query pipeline."""

    answer: str = Field(..., description="LLM-generated answer grounded in retrieved context.")
    sources: List[RetrievedChunk] = Field(
        ..., description="The chunks that were used as context, ranked by final_score."
    )
    total_candidates: int = Field(
        ..., description="Total number of candidates fetched before reranking."
    )

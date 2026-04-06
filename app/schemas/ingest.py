from __future__ import annotations

"""Pydantic models for the /ingest endpoint."""

from typing import List

from pydantic import BaseModel, Field


class IngestRequest(BaseModel):
    """Payload for ingesting a new document into the knowledge base."""

    content: str = Field(
        ...,
        min_length=1,
        description="The full text content of the document to ingest.",
    )
    source: str = Field(
        default="unknown",
        description="Human-readable origin (filename, URL, ticket ID, etc.).",
    )


class IngestChunkInfo(BaseModel):
    """Summary of a single chunk that was stored."""

    chunk_id: str
    chunk_index: int
    content_preview: str = Field(
        ..., description="First 120 characters of the chunk."
    )


class IngestResponse(BaseModel):
    """Response returned after successful ingestion."""

    doc_id: str = Field(..., description="Stable document identifier (SHA-256).")
    source: str
    total_chunks: int
    chunks: List[IngestChunkInfo]
    message: str = "Document ingested successfully."

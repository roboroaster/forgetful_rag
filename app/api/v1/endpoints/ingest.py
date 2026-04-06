"""
Ingest endpoint — upload documents into the knowledge base.

POST /api/v1/ingest
  Body: { "content": "...", "source": "filename.pdf" }
"""

from fastapi import APIRouter
from langfuse import observe

from app.schemas.ingest import IngestRequest, IngestResponse
from app.services.ingestion import ingest_document

router = APIRouter(tags=["ingestion"])


@router.post(
    "/ingest",
    response_model=IngestResponse,
    summary="Ingest a document into the knowledge base",
)
@observe(name="ingest-endpoint")
async def ingest_endpoint(request: IngestRequest) -> IngestResponse:
    """
    Accept a document's text content, split it into chunks,
    embed each chunk, and store in ChromaDB with metadata.
    """
    return ingest_document(content=request.content, source=request.source)

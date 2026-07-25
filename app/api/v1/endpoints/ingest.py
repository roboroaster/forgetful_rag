"""
Ingest endpoint — upload documents into the knowledge base.

POST /api/v1/ingest
  Body: { "content": "...", "source": "filename.pdf" }

POST /api/v1/ingest/file
  Body: multipart/form-data with `file`
"""

import os
import shutil
import tempfile
from fastapi import APIRouter, File, UploadFile, HTTPException, status
from langfuse import observe

from app.core.config import get_settings
from app.schemas.ingest import IngestRequest, IngestResponse
from app.services.ingestion import ingest_document
from app.services.parsers import get_parser_for_file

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


@router.post(
    "/ingest/file",
    response_model=IngestResponse,
    summary="Ingest a document file into the knowledge base",
)
@observe(name="ingest-file-endpoint")
async def ingest_file_endpoint(file: UploadFile = File(...)) -> IngestResponse:
    """
    Accept a file upload, parse it to extract text, split into chunks,
    embed each chunk, and store in ChromaDB with metadata.
    """
    settings = get_settings()
    
    # Check file size if it's available in the file object (fastapi > 0.100.0)
    if file.size and file.size > settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Maximum size is {settings.MAX_UPLOAD_SIZE_MB}MB",
        )

    parser = get_parser_for_file(file.filename)
    if not parser:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Unsupported file type for {file.filename}",
        )

    # Save to a temporary file
    fd, temp_path = tempfile.mkstemp(suffix=os.path.splitext(file.filename)[1])
    os.close(fd)
    
    try:
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Check actual size on disk as a fallback
        if os.path.getsize(temp_path) > settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File too large. Maximum size is {settings.MAX_UPLOAD_SIZE_MB}MB",
            )
            
        content = parser.parse(temp_path)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error parsing file: {str(e)}",
        )
    finally:
        os.remove(temp_path)

    if not content or not content.strip():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Could not extract text from the file.",
        )

    return ingest_document(content=content, source=file.filename)

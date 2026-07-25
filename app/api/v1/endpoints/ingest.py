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
    import uuid
    settings = get_settings()
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    
    unique_id = str(uuid.uuid4())
    safe_filename = f"{unique_id}.txt"
    file_path = os.path.join(settings.UPLOAD_DIR, safe_filename)
    
    content_bytes = request.content.encode("utf-8")
    file_size = len(content_bytes)
    
    with open(file_path, "wb") as f:
        f.write(content_bytes)
        
    source = request.source
    if not source.endswith(".txt") and not source.endswith(".md"):
        source = f"{source}.txt"
        
    return ingest_document(content=request.content, source=source, file_size=file_size, local_path=file_path)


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
    import uuid
    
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

    # Ensure upload directory exists
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    
    # Save to a permanent file with a UUID to prevent collisions
    unique_id = str(uuid.uuid4())
    ext = os.path.splitext(file.filename)[1]
    safe_filename = f"{unique_id}{ext}"
    file_path = os.path.join(settings.UPLOAD_DIR, safe_filename)
    
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        file_size = os.path.getsize(file_path)
        # Check actual size on disk as a fallback
        if file_size > settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024:
            os.remove(file_path)
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File too large. Maximum size is {settings.MAX_UPLOAD_SIZE_MB}MB",
            )
            
        content = parser.parse(file_path)
    except Exception as e:
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error parsing file: {str(e)}",
        )

    if not content or not content.strip():
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Could not extract text from the file.",
        )

    # We store the original filename as the source, not the UUID one
    return ingest_document(content=content, source=file.filename, file_size=file_size, local_path=file_path)

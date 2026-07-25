"""
Documents endpoint - manage knowledge base documents.

GET /api/v1/documents
PATCH /api/v1/documents/{doc_id}/toggle
DELETE /api/v1/documents/{doc_id}
"""

import os
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
import logging

from app.db.chroma import get_collection

router = APIRouter(tags=["documents"])
logger = logging.getLogger(__name__)

class DocumentResponse(BaseModel):
    doc_id: str
    source: str
    format: str
    file_size: int
    is_enabled: bool

class ToggleRequest(BaseModel):
    is_enabled: bool

@router.get("/documents", response_model=list[DocumentResponse])
async def list_documents():
    collection = get_collection()
    results = collection.get(include=["metadatas"])
    
    metadatas = results.get("metadatas", [])
    
    # Group by doc_id
    docs_map = {}
    for meta in metadatas:
        if not meta:
            continue
        doc_id = meta.get("doc_id")
        if not doc_id or doc_id in docs_map:
            continue
            
        source = meta.get("source", "unknown")
        ext = os.path.splitext(source)[1].replace(".", "").upper() or "TXT"
        
        docs_map[doc_id] = DocumentResponse(
            doc_id=doc_id,
            source=source,
            format=ext,
            file_size=meta.get("file_size", 0),
            is_enabled=meta.get("is_enabled", True)
        )
        
    return list(docs_map.values())

@router.patch("/documents/{doc_id}/toggle")
async def toggle_document(doc_id: str, req: ToggleRequest):
    collection = get_collection()
    results = collection.get(where={"doc_id": doc_id}, include=["metadatas"])
    ids = results.get("ids", [])
    metadatas = results.get("metadatas", [])
    
    if not ids:
        raise HTTPException(status_code=404, detail="Document not found")
        
    update_metadatas = []
    for meta in metadatas:
        meta["is_enabled"] = req.is_enabled
        update_metadatas.append(meta)
        
    batch_size = 4000
    for i in range(0, len(ids), batch_size):
        collection.update(
            ids=ids[i : i + batch_size],
            metadatas=update_metadatas[i : i + batch_size],
        )
    return {"status": "success", "doc_id": doc_id, "is_enabled": req.is_enabled}

@router.delete("/documents/{doc_id}")
async def delete_document(doc_id: str):
    collection = get_collection()
    results = collection.get(where={"doc_id": doc_id}, include=["metadatas"])
    ids = results.get("ids", [])
    metadatas = results.get("metadatas", [])
    
    if not ids:
        raise HTTPException(status_code=404, detail="Document not found")
        
    # Find local path to delete file
    local_path = None
    for meta in metadatas:
        if meta and meta.get("local_path"):
            local_path = meta.get("local_path")
            break
            
    if local_path and os.path.exists(local_path):
        try:
            os.remove(local_path)
            logger.info(f"Deleted local file: {local_path}")
        except Exception as e:
            logger.error(f"Failed to delete local file {local_path}: {e}")
            
    collection.delete(where={"doc_id": doc_id})
    return {"status": "success", "doc_id": doc_id}


from fastapi.responses import FileResponse, Response
import urllib.parse

@router.get("/documents/{doc_id}/download")
async def download_document(doc_id: str):
    collection = get_collection()
    results = collection.get(where={"doc_id": doc_id}, include=["metadatas", "documents"])
    ids = results.get("ids", [])
    metadatas = results.get("metadatas", [])
    documents = results.get("documents", [])
    
    if not ids:
        raise HTTPException(status_code=404, detail="Document not found")
        
    source = "document.txt"
    local_path = None
    for meta in metadatas:
        if meta:
            if meta.get("source"):
                source = meta.get("source")
            if meta.get("local_path"):
                local_path = meta.get("local_path")
            
    # Properly encode the filename for the Content-Disposition header
    encoded_filename = urllib.parse.quote(source)
    headers = {
        "Content-Disposition": f"attachment; filename*=UTF-8''{encoded_filename}"
    }

    if local_path and os.path.exists(local_path):
        return FileResponse(local_path, headers=headers)
        
    # If file doesn't exist on disk, check if it was originally an uploaded binary file
    ext = os.path.splitext(source)[1].lower()
    text_extensions = {".txt", ".md", "", ".log"}
    if ext not in text_extensions:
        raise HTTPException(status_code=404, detail="Original file not found on server storage.")
        
    # Fallback: reassemble from chunks (for older plaintext documents)
    # Sort chunks by chunk_index to maintain order
    chunk_data = []
    for meta, doc in zip(metadatas, documents):
        idx = meta.get("chunk_index", 0) if meta else 0
        chunk_data.append((idx, doc))
        
    chunk_data.sort(key=lambda x: x[0])
    
    # We join without extra newlines because the overlap/chunking already contains the source text.
    # It might have slight overlaps if langchain's RecursiveCharacterTextSplitter overlaps, 
    # but it's the best we can do for legacy plaintext without a local_path.
    full_text = "\n\n---CHUNK OVERLAP---\n\n".join(doc for idx, doc in chunk_data)
    
    # If the source didn't have a .txt extension natively, append it
    if not source.endswith(".txt"):
        encoded_filename = urllib.parse.quote(source + ".txt")
        headers["Content-Disposition"] = f"attachment; filename*=UTF-8''{encoded_filename}"

    return Response(
        content=full_text,
        media_type="text/plain",
        headers=headers
    )

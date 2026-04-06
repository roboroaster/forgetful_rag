"""Health-check endpoint — liveness & readiness."""

from fastapi import APIRouter

from app.db.chroma import get_collection

router = APIRouter(tags=["health"])


@router.get("/health", summary="Liveness check")
async def health() -> dict:
    """Basic liveness probe — returns 200 if the service is running."""
    return {"status": "ok"}


@router.get("/health/ready", summary="Readiness check")
async def readiness() -> dict:
    """
    Readiness probe — verifies ChromaDB is accessible
    and reports the number of indexed documents.
    """
    try:
        collection = get_collection()
        count = collection.count()
        return {
            "status": "ready",
            "collection": collection.name,
            "document_count": count,
        }
    except Exception as e:
        return {"status": "not_ready", "error": str(e)}

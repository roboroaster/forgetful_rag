"""Aggregated v1 API router — includes all endpoint sub-routers."""

from fastapi import APIRouter

from app.api.v1.endpoints import health, ingest, query, documents

router = APIRouter(prefix="/api/v1")

router.include_router(health.router)
router.include_router(ingest.router)
router.include_router(query.router)
router.include_router(documents.router)

"""
Query endpoint — ask questions of the knowledge base.

POST /api/v1/query
  Body: { "question": "...", "k_final": 5 }
"""

from fastapi import APIRouter
from langfuse import observe

from app.schemas.query import QueryRequest, QueryResponse
from app.services.generation import generate_answer
from app.services.retrieval import retrieve_and_rerank

router = APIRouter(tags=["query"])


@router.post(
    "/query",
    response_model=QueryResponse,
    summary="Ask a question — retrieves context with time-decay reranking",
)
@observe(name="query-endpoint")
async def query_endpoint(request: QueryRequest) -> QueryResponse:
    """
    Full RAG pipeline:
      1. Retrieve candidates from ChromaDB.
      2. Rerank using the time-decay composite score.
      3. Generate an LLM answer grounded in the top chunks.
    """
    # Retrieval + reranking
    chunks = retrieve_and_rerank(
        question=request.question,
        k_final_override=request.k_final,
    )

    total_candidates = len(chunks)  # after reranking; full count logged inside service

    # Generation
    answer = await generate_answer(
        question=request.question,
        context_chunks=chunks,
    )

    return QueryResponse(
        answer=answer,
        sources=chunks,
        total_candidates=total_candidates,
    )

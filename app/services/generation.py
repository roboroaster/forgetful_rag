"""
Generation service — LLM chain for answering questions using retrieved context.

Uses LangChain's prompt → LLM → StrOutputParser pipeline with
Langfuse CallbackHandler for automatic token/cost tracking.
"""

from __future__ import annotations

import logging

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langfuse import observe

from app.core.config import get_settings
from app.observability.langfuse import get_langfuse_handler
from app.schemas.query import RetrievedChunk

logger = logging.getLogger(__name__)

# ── Prompt Template ────────────────────────────────────────────────────────

SYSTEM_PROMPT = """\
You are an internal knowledge-base assistant. Answer the user's question
using ONLY the context provided below. If the context does not contain
enough information to answer, say so clearly — do not fabricate information.

Cite the source of each piece of information using [Source: <source>] notation.

CONTEXT:
{context}
"""

_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", SYSTEM_PROMPT),
        ("human", "{question}"),
    ]
)


def _format_context(chunks: list[RetrievedChunk]) -> str:
    """Format retrieved chunks into a numbered context block for the LLM."""
    parts: list[str] = []
    for i, chunk in enumerate(chunks, 1):
        parts.append(
            f"[{i}] (Source: {chunk.source} | Relevance: {chunk.final_score:.3f})\n"
            f"{chunk.content}"
        )
    return "\n\n---\n\n".join(parts)


@observe(name="generate-answer")
async def generate_answer(question: str, context_chunks: list[RetrievedChunk]) -> str:
    """
    Run the LLM chain to produce an answer grounded in retrieved context.

    The Langfuse CallbackHandler auto-captures:
    - Model name
    - Input/output token counts
    - Estimated cost
    - Latency
    """
    settings = get_settings()
    handler = get_langfuse_handler()

    llm = ChatOpenAI(
        model=settings.LLM_MODEL_NAME,
        temperature=0.1,
        api_key=settings.OPENAI_API_KEY,
    )

    chain = _prompt | llm | StrOutputParser()

    context_text = _format_context(context_chunks)

    result = await chain.ainvoke(
        {"question": question, "context": context_text},
        config={"callbacks": [handler]},
    )

    logger.info("Generated answer (%d chars) for question: %s", len(result), question[:80])
    return result

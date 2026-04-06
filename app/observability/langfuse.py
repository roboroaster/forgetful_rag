from __future__ import annotations

"""
Langfuse observability integration.

Provides:
- A singleton Langfuse client for manual span/event reporting.
- A factory for LangChain CallbackHandler instances that auto-nest under
  the active @observe() trace context.
"""

import logging

from langfuse import Langfuse
from langfuse.langchain import CallbackHandler

logger = logging.getLogger(__name__)

_langfuse_client: Langfuse | None = None


def get_langfuse_client() -> Langfuse:
    """
    Return the singleton Langfuse client.

    Reads LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY, LANGFUSE_HOST
    from environment variables automatically.
    """
    global _langfuse_client
    if _langfuse_client is None:
        _langfuse_client = Langfuse()
        logger.info("Langfuse client initialised")
    return _langfuse_client


def get_langfuse_handler() -> CallbackHandler:
    """
    Create a LangChain CallbackHandler that auto-nests under the
    current @observe() trace.

    Must be called inside a function decorated with @observe() so
    that it picks up the active trace context via contextvars.
    """
    return CallbackHandler()


def flush_langfuse() -> None:
    """Flush any pending events to Langfuse. Call on app shutdown."""
    if _langfuse_client is not None:
        _langfuse_client.flush()
        logger.info("Langfuse client flushed.")

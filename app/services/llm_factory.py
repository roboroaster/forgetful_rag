"""
LLM provider factory — returns the correct LangChain chat model and
embedding model based on the configured LLM_PROVIDER setting.

Supported providers:
  - "openai"  → ChatOpenAI + OpenAIEmbeddings
  - "google"  → ChatGoogleGenerativeAI + GoogleGenerativeAIEmbeddings
  - "local"   → HuggingFaceEmbeddings (Embeddings only)

Imports for each provider are done lazily so the unused provider's
package does not need to be installed.
"""

from __future__ import annotations

import logging

from langchain_core.embeddings import Embeddings
from langchain_core.language_models import BaseChatModel

from app.core.config import get_settings

logger = logging.getLogger(__name__)

_SUPPORTED_PROVIDERS = ("openai", "google", "local")


def get_chat_llm(temperature: float = 0.1) -> BaseChatModel:
    """
    Return the configured LangChain chat model.

    Uses ``LLM_PROVIDER`` from settings to decide which backend to
    instantiate.  The ``temperature`` parameter is forwarded to the
    underlying model constructor.
    """
    settings = get_settings()
    provider = settings.LLM_PROVIDER.lower().strip()

    if provider == "openai":
        from langchain_openai import ChatOpenAI

        logger.debug("Creating ChatOpenAI (model=%s)", settings.LLM_MODEL_NAME)
        return ChatOpenAI(
            model=settings.LLM_MODEL_NAME,
            temperature=temperature,
            api_key=settings.OPENAI_API_KEY,
        )

    if provider == "google":
        from langchain_google_genai import ChatGoogleGenerativeAI

        logger.debug("Creating ChatGoogleGenerativeAI (model=%s)", settings.GOOGLE_LLM_MODEL_NAME)
        return ChatGoogleGenerativeAI(
            model=settings.GOOGLE_LLM_MODEL_NAME,
            temperature=temperature,
            google_api_key=settings.GOOGLE_API_KEY,
        )

    raise ValueError(
        f"Unknown LLM_PROVIDER '{provider}'. "
        f"Supported providers: {', '.join(_SUPPORTED_PROVIDERS)}"
    )


def get_embedding_function() -> Embeddings:
    """
    Return the configured LangChain embedding model.

    Uses ``EMBEDDING_PROVIDER`` from settings to decide which backend to
    instantiate.
    """
    settings = get_settings()
    provider = settings.EMBEDDING_PROVIDER.lower().strip()

    if provider == "local":
        from langchain_huggingface import HuggingFaceEmbeddings

        logger.debug("Creating HuggingFaceEmbeddings (model=%s)", settings.LOCAL_EMBEDDING_MODEL_NAME)
        return HuggingFaceEmbeddings(
            model_name=settings.LOCAL_EMBEDDING_MODEL_NAME,
        )

    if provider == "openai":
        from langchain_openai import OpenAIEmbeddings

        logger.debug("Creating OpenAIEmbeddings (model=%s)", settings.EMBEDDING_MODEL_NAME)
        return OpenAIEmbeddings(
            model=settings.EMBEDDING_MODEL_NAME,
            api_key=settings.OPENAI_API_KEY,
        )

    if provider == "google":
        from langchain_google_genai import GoogleGenerativeAIEmbeddings

        logger.debug(
            "Creating GoogleGenerativeAIEmbeddings (model=%s)",
            settings.GOOGLE_EMBEDDING_MODEL_NAME,
        )
        return GoogleGenerativeAIEmbeddings(
            model=settings.GOOGLE_EMBEDDING_MODEL_NAME,
            google_api_key=settings.GOOGLE_API_KEY,
        )

    raise ValueError(
        f"Unknown LLM_PROVIDER '{provider}'. "
        f"Supported providers: {', '.join(_SUPPORTED_PROVIDERS)}"
    )

"""Tests for the LLM provider factory module."""

from __future__ import annotations

from unittest.mock import patch

import pytest


class TestGetChatLLM:
    """Verify that get_chat_llm returns the correct model type per provider."""

    def test_openai_provider_returns_chat_openai(self, monkeypatch):
        """LLM_PROVIDER=openai should return a ChatOpenAI instance."""
        monkeypatch.setenv("LLM_PROVIDER", "openai")
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")

        from app.core.config import get_settings
        get_settings.cache_clear()

        from app.services.llm_factory import get_chat_llm
        from langchain_openai import ChatOpenAI

        llm = get_chat_llm()
        assert isinstance(llm, ChatOpenAI)

    def test_google_provider_returns_chat_google(self, monkeypatch):
        """LLM_PROVIDER=google should return a ChatGoogleGenerativeAI instance."""
        monkeypatch.setenv("LLM_PROVIDER", "google")
        monkeypatch.setenv("GOOGLE_API_KEY", "test-google-key")

        from app.core.config import get_settings
        get_settings.cache_clear()

        from app.services.llm_factory import get_chat_llm
        from langchain_google_genai import ChatGoogleGenerativeAI

        llm = get_chat_llm()
        assert isinstance(llm, ChatGoogleGenerativeAI)

    def test_unknown_provider_raises_error(self, monkeypatch):
        """An unknown LLM_PROVIDER should raise ValueError."""
        monkeypatch.setenv("LLM_PROVIDER", "anthropic")

        from app.core.config import get_settings
        get_settings.cache_clear()

        from app.services.llm_factory import get_chat_llm

        with pytest.raises(ValueError, match="Unknown LLM_PROVIDER"):
            get_chat_llm()

    def test_provider_case_insensitive(self, monkeypatch):
        """Provider name should be case-insensitive."""
        monkeypatch.setenv("LLM_PROVIDER", "OpenAI")
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")

        from app.core.config import get_settings
        get_settings.cache_clear()

        from app.services.llm_factory import get_chat_llm
        from langchain_openai import ChatOpenAI

        llm = get_chat_llm()
        assert isinstance(llm, ChatOpenAI)


class TestGetEmbeddingFunction:
    """Verify that get_embedding_function returns the correct type per provider."""

    def test_openai_embeddings(self, monkeypatch):
        """EMBEDDING_PROVIDER=openai should return OpenAIEmbeddings."""
        monkeypatch.setenv("EMBEDDING_PROVIDER", "openai")
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")

        from app.core.config import get_settings
        get_settings.cache_clear()

        from app.services.llm_factory import get_embedding_function
        from langchain_openai import OpenAIEmbeddings

        embeddings = get_embedding_function()
        assert isinstance(embeddings, OpenAIEmbeddings)

    def test_google_embeddings(self, monkeypatch):
        """EMBEDDING_PROVIDER=google should return GoogleGenerativeAIEmbeddings."""
        monkeypatch.setenv("EMBEDDING_PROVIDER", "google")
        monkeypatch.setenv("GOOGLE_API_KEY", "test-google-key")

        from app.core.config import get_settings
        get_settings.cache_clear()

        from app.services.llm_factory import get_embedding_function
        from langchain_google_genai import GoogleGenerativeAIEmbeddings

        embeddings = get_embedding_function()
        assert isinstance(embeddings, GoogleGenerativeAIEmbeddings)

    def test_unknown_provider_raises_error(self, monkeypatch):
        """An unknown EMBEDDING_PROVIDER should raise ValueError for embeddings too."""
        monkeypatch.setenv("EMBEDDING_PROVIDER", "cohere")

        from app.core.config import get_settings
        get_settings.cache_clear()

        from app.services.llm_factory import get_embedding_function

        with pytest.raises(ValueError, match="Unknown EMBEDDING_PROVIDER"):
            get_embedding_function()

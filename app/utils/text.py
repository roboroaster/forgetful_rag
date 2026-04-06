"""
Text processing utilities — hashing and chunking helpers.
"""

import hashlib

from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.config import get_settings


def content_hash(text: str) -> str:
    """Return a SHA-256 hex digest for the given text."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def split_text(text: str) -> list[str]:
    """
    Split text into chunks using LangChain's RecursiveCharacterTextSplitter.

    Chunk size and overlap are driven by the application settings.
    """
    settings = get_settings()
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.CHUNK_SIZE,
        chunk_overlap=settings.CHUNK_OVERLAP,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    return splitter.split_text(text)

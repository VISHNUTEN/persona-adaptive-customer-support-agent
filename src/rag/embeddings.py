"""Embedding model and FAISS vector index management."""

from pathlib import Path

from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

from src.utils.config import EMBEDDING_MODEL, FAISS_INDEX_DIR, GOOGLE_API_KEY


def get_embedding_model() -> GoogleGenerativeAIEmbeddings:
    """Return GoogleGenerativeAI-based embedding model."""
    return GoogleGenerativeAIEmbeddings(
        model=EMBEDDING_MODEL,
        google_api_key=GOOGLE_API_KEY
    )


def create_index(chunks: list[Document]) -> FAISS:
    """Create a FAISS index from document chunks."""
    embeddings = get_embedding_model()
    return FAISS.from_documents(chunks, embeddings)


def save_index(vector_store: FAISS, index_dir: Path | None = None) -> None:
    """Persist FAISS index to disk."""
    target = index_dir or FAISS_INDEX_DIR
    target.mkdir(parents=True, exist_ok=True)
    vector_store.save_local(str(target))


def load_index(index_dir: Path | None = None) -> FAISS:
    """Load FAISS index from disk."""
    target = index_dir or FAISS_INDEX_DIR
    embeddings = get_embedding_model()
    return FAISS.load_local(
        str(target),
        embeddings,
        allow_dangerous_deserialization=True,
    )

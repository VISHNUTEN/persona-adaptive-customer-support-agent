"""Load PDF and TXT support documents into LangChain Document objects."""

from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_core.documents import Document


def load_documents(docs_dir: Path) -> list[Document]:
    """Load all PDF and TXT files from the docs directory."""
    documents: list[Document] = []

    if not docs_dir.exists():
        return documents

    for file_path in sorted(docs_dir.iterdir()):
        if file_path.suffix.lower() == ".pdf":
            loader = PyPDFLoader(str(file_path))
            pages = loader.load()
            for page in pages:
                page.metadata["source"] = file_path.name
                if "page" not in page.metadata:
                    page.metadata["page"] = page.metadata.get("page", 0)
            documents.extend(pages)
        elif file_path.suffix.lower() == ".txt":
            loader = TextLoader(str(file_path), encoding="utf-8")
            docs = loader.load()
            for doc in docs:
                doc.metadata["source"] = file_path.name
                doc.metadata["page"] = 0
            documents.extend(docs)

    return documents

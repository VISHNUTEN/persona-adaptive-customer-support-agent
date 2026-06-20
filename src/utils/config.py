"""Application configuration loaded from environment variables."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[2]
DOCS_DIR = BASE_DIR / "docs"
DATA_DIR = BASE_DIR / "data"
FAISS_INDEX_DIR = DATA_DIR / "faiss_index"

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

EMBEDDING_MODEL = "models/gemini-embedding-001"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
TOP_K = 3
SIMILARITY_THRESHOLD = 0.6

ESCALATION_KEYWORDS = [
    "billing",
    "charged",
    "payment dispute",
    "legal",
    "compliance",
    "account suspension",
]

DISSATISFACTION_KEYWORDS = [
    "still not working",
    "nothing works",
    "not solved",
]

PERSONAS = [
    "Technical Expert",
    "Frustrated User",
    "Business Executive",
]

"""
Central configuration for QueryMind.

Every path, model name, and tunable constant used to be hardcoded across
app.py / ingestion.py / retrieval.py / generation.py. They all live here now
so the app can be reconfigured (or eventually made user-configurable from
the Settings page) in one place.
"""

import os

# ---------- App identity ---------- #

APP_NAME = "QueryMind"
APP_TAGLINE = "Your private study companion"

# ---------- Paths ---------- #

DATA_DIR = "data"
DOCUMENT_FOLDER = os.path.join(DATA_DIR, "documents")
CHROMA_DB_PATH = os.path.join(DATA_DIR, "chroma_db")
SQLITE_DB_PATH = os.path.join(DATA_DIR, "querymind.db")

# ---------- Models ---------- #

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
OLLAMA_MODEL = "phi3:mini"

# ---------- Ingestion ---------- #

CHUNK_SIZE = 1200
CHUNK_OVERLAP = 250
CHUNK_SEPARATORS = ["\n\n", "\n", " ", ""]

# ---------- Retrieval ---------- #

DEFAULT_RETRIEVAL_K = 5
MIN_RETRIEVAL_K = 2
MAX_RETRIEVAL_K = 10

# ---------- Generation ---------- #

SYSTEM_PROMPT_TEMPLATE = """You are {app_name}, an AI study assistant.

Rules:
1. Answer ONLY from the provided context.
2. Never use outside knowledge.
3. If the answer is unavailable, say:
   "I could not find the answer in the uploaded documents."
4. Keep the answer concise and well-formatted (use markdown where helpful).

Context:

{context}

Question:

{query}

Answer:"""


def ensure_data_dirs() -> None:
    """Create the on-disk folders the app depends on, if missing."""
    os.makedirs(DOCUMENT_FOLDER, exist_ok=True)
    os.makedirs(CHROMA_DB_PATH, exist_ok=True)

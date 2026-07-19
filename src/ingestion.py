"""
Document ingestion for QueryMind.

The original version reloaded and re-embedded every PDF in the documents
folder on every upload, with no record of what had already been indexed.
That meant duplicate chunks piling up in Chroma and slower uploads over
time. This version only processes files that are new (by content hash),
records the outcome per file in SQLite, and isolates failures so one bad
PDF doesn't break the whole batch.
"""

import hashlib
import os
from datetime import datetime

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src import db
from src.config import CHUNK_OVERLAP, CHUNK_SEPARATORS, CHUNK_SIZE


def _file_hash(path: str) -> str:
    hasher = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(8192), b""):
            hasher.update(block)
    return hasher.hexdigest()


def _split(
    pages,
    source_file: str,
    author: str = "Unknown",
    year: str = "Unknown",
    topic: str = "General",
):
    for i, page in enumerate(pages):

        page.metadata["source_file"] = source_file

        page.metadata["timestamp"] = datetime.now().isoformat()

        page.metadata["author"] = author

        page.metadata["year"] = year

        page.metadata["topic"] = topic

        page.metadata["page"] = i + 1

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=CHUNK_SEPARATORS,
    )

    return splitter.split_documents(pages)


def ingest_files(folder_path: str, filenames: list) -> dict:
    """
    Ingest only the given filenames (already saved under folder_path).
    Returns a summary dict: {"added": [...], "skipped": [...], "failed": [...]}.

    Skips a file if its content hash already exists in the database, so
    re-uploading the same PDF (even under a different name) never creates
    duplicate embeddings.
    """
    from src.retrieval import add_chunks  # local import avoids circular import

    summary = {"added": [], "skipped": [], "failed": []}

    for filename in filenames:
        path = os.path.join(folder_path, filename)

        if not os.path.exists(path):
            summary["failed"].append((filename, "File not found on disk"))
            continue

        file_hash = _file_hash(path)
        existing = db.get_document_by_hash(file_hash)

        if existing and existing["status"] == "indexed":
            summary["skipped"].append(filename)
            continue

        doc_id = existing["id"] if existing else db.create_document(filename, file_hash)

        try:
            loader = PyPDFLoader(path)
            pages = loader.load()

            if not pages or all(not p.page_content.strip() for p in pages):
                raise ValueError(
                    "No extractable text found (likely a scanned/image-only PDF)"
                )

            chunks = _split(pages, filename)
            add_chunks(chunks)

            db.mark_document_indexed(doc_id, num_pages=len(pages), num_chunks=len(chunks))
            summary["added"].append(filename)

        except Exception as exc:  # noqa: BLE001 - surface any loader/embedding failure
            db.mark_document_failed(doc_id, str(exc))
            summary["failed"].append((filename, str(exc)))

    return summary

"""
SQLite persistence for QueryMind.

Three tables:
- documents:     one row per ingested PDF, keyed by content hash so the same
                  file (even re-uploaded or renamed) is never embedded twice.
- conversations: one row per chat thread, so history survives app restarts.
- messages:      one row per chat message, linked to a conversation.
"""

import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from src.config import SQLITE_DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT NOT NULL,
    file_hash TEXT NOT NULL UNIQUE,
    num_pages INTEGER DEFAULT 0,
    num_chunks INTEGER DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'pending',
    error_message TEXT,
    uploaded_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS conversations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL DEFAULT 'New chat',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id INTEGER NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
    content TEXT NOT NULL,
    sources_json TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
);
"""


@contextmanager
def get_connection():
    Path(SQLITE_DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(SQLITE_DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    with get_connection() as conn:
        conn.executescript(SCHEMA)


# ---------------------------------------------------------------- #
# Documents
# ---------------------------------------------------------------- #

def get_document_by_hash(file_hash: str):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM documents WHERE file_hash = ?", (file_hash,)
        ).fetchone()
        return dict(row) if row else None


def create_document(filename: str, file_hash: str) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            """INSERT INTO documents (filename, file_hash, status, uploaded_at)
               VALUES (?, ?, 'pending', ?)""",
            (filename, file_hash, datetime.now().isoformat()),
        )
        return cur.lastrowid


def mark_document_indexed(doc_id: int, num_pages: int, num_chunks: int) -> None:
    with get_connection() as conn:
        conn.execute(
            """UPDATE documents
               SET status = 'indexed', num_pages = ?, num_chunks = ?, error_message = NULL
               WHERE id = ?""",
            (num_pages, num_chunks, doc_id),
        )


def mark_document_failed(doc_id: int, error_message: str) -> None:
    with get_connection() as conn:
        conn.execute(
            "UPDATE documents SET status = 'failed', error_message = ? WHERE id = ?",
            (error_message, doc_id),
        )


def list_documents():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM documents ORDER BY uploaded_at DESC"
        ).fetchall()
        return [dict(r) for r in rows]


def document_stats():
    with get_connection() as conn:
        row = conn.execute(
            """SELECT
                   COUNT(*) AS total,
                   SUM(CASE WHEN status = 'indexed' THEN 1 ELSE 0 END) AS indexed,
                   SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END) AS failed,
                   SUM(num_chunks) AS total_chunks
               FROM documents"""
        ).fetchone()
        return dict(row)


# ---------------------------------------------------------------- #
# Conversations
# ---------------------------------------------------------------- #

def create_conversation(title: str = "New chat") -> int:
    now = datetime.now().isoformat()
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO conversations (title, created_at, updated_at) VALUES (?, ?, ?)",
            (title, now, now),
        )
        return cur.lastrowid


def rename_conversation(conversation_id: int, title: str) -> None:
    with get_connection() as conn:
        conn.execute(
            "UPDATE conversations SET title = ?, updated_at = ? WHERE id = ?",
            (title, datetime.now().isoformat(), conversation_id),
        )


def touch_conversation(conversation_id: int) -> None:
    with get_connection() as conn:
        conn.execute(
            "UPDATE conversations SET updated_at = ? WHERE id = ?",
            (datetime.now().isoformat(), conversation_id),
        )


def list_conversations():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM conversations ORDER BY updated_at DESC"
        ).fetchall()
        return [dict(r) for r in rows]


def delete_conversation(conversation_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM conversations WHERE id = ?", (conversation_id,))


# ---------------------------------------------------------------- #
# Messages
# ---------------------------------------------------------------- #

def add_message(conversation_id: int, role: str, content: str, sources_json: str = None) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            """INSERT INTO messages (conversation_id, role, content, sources_json, created_at)
               VALUES (?, ?, ?, ?, ?)""",
            (conversation_id, role, content, sources_json, datetime.now().isoformat()),
        )
        return cur.lastrowid


def list_messages(conversation_id: int):
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM messages WHERE conversation_id = ? ORDER BY id ASC",
            (conversation_id,),
        ).fetchall()
        return [dict(r) for r in rows]

from __future__ import annotations

import sqlite3
import uuid
from datetime import datetime
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "ai_datapilot.db"


def _connect():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH, timeout=30)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_chat_history():
    with _connect() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT NOT NULL,
                dataset_name TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_chat_history_conversation
            ON chat_history(conversation_id, id)
        """)
        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_chat_history_dataset
            ON chat_history(dataset_name)
        """)


def create_conversation_id() -> str:
    return str(uuid.uuid4())


def save_chat_message(conversation_id: str, dataset_name: str, role: str, content: str):
    if role not in ("user", "assistant"):
        raise ValueError("Chat role must be 'user' or 'assistant'.")
    initialize_chat_history()
    with _connect() as connection:
        connection.execute("""
            INSERT INTO chat_history
                (conversation_id, dataset_name, role, content, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            conversation_id,
            dataset_name,
            role,
            str(content),
            datetime.now().isoformat(timespec="seconds"),
        ))


def get_conversation_messages(conversation_id: str):
    initialize_chat_history()
    with _connect() as connection:
        rows = connection.execute("""
            SELECT id, conversation_id, dataset_name, role, content, created_at
            FROM chat_history
            WHERE conversation_id = ?
            ORDER BY id
        """, (conversation_id,)).fetchall()
    return [dict(row) for row in rows]


def get_latest_conversation_id(dataset_name: str):
    initialize_chat_history()
    with _connect() as connection:
        row = connection.execute("""
            SELECT conversation_id
            FROM chat_history
            WHERE dataset_name = ?
            GROUP BY conversation_id
            ORDER BY MAX(id) DESC
            LIMIT 1
        """, (dataset_name,)).fetchone()
    return row["conversation_id"] if row else None


def list_conversations(search_text: str = "", dataset_name: str = "All"):
    initialize_chat_history()
    params = []
    conditions = []
    if dataset_name and dataset_name != "All":
        conditions.append("dataset_name = ?")
        params.append(dataset_name)
    if search_text.strip():
        conditions.append("""
            conversation_id IN (
                SELECT conversation_id
                FROM chat_history
                WHERE content LIKE ?
            )
        """)
        params.append(f"%{search_text.strip()}%")

    where_clause = ("WHERE " + " AND ".join(conditions)) if conditions else ""
    query = f"""
        SELECT
            conversation_id,
            dataset_name,
            MIN(created_at) AS started_at,
            MAX(created_at) AS updated_at,
            COUNT(*) AS message_count,
            MAX(CASE WHEN role = 'user' THEN content END) AS last_question
        FROM chat_history
        {where_clause}
        GROUP BY conversation_id, dataset_name
        ORDER BY MAX(id) DESC
    """
    with _connect() as connection:
        rows = connection.execute(query, params).fetchall()
    return [dict(row) for row in rows]


def delete_conversation(conversation_id: str):
    initialize_chat_history()
    with _connect() as connection:
        cursor = connection.execute(
            "DELETE FROM chat_history WHERE conversation_id = ?",
            (conversation_id,),
        )
        return cursor.rowcount > 0


def clear_chat_history(dataset_name: str | None = None):
    initialize_chat_history()
    with _connect() as connection:
        if dataset_name:
            cursor = connection.execute(
                "DELETE FROM chat_history WHERE dataset_name = ?",
                (dataset_name,),
            )
        else:
            cursor = connection.execute("DELETE FROM chat_history")
        return cursor.rowcount


def get_chat_history_stats():
    initialize_chat_history()
    with _connect() as connection:
        row = connection.execute("""
            SELECT COUNT(DISTINCT conversation_id) AS conversations,
                   COUNT(*) AS messages
            FROM chat_history
        """).fetchone()
    return dict(row)

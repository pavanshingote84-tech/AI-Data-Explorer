
from datetime import datetime

from core.storage import get_connection, initialize_database


# ==========================================
# INITIALIZE SQL QUERY HISTORY TABLE
# ==========================================

def initialize_query_history():

    initialize_database()

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS sql_query_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                dataset_name TEXT NOT NULL,
                query_text TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)


# ==========================================
# SAVE SQL QUERY
# ==========================================

def save_query_history(dataset_name, query_text):

    initialize_query_history()

    created_at = datetime.now().strftime(
        "%d-%m-%Y %I:%M:%S %p"
    )

    with get_connection() as connection:

        connection.execute("""
            INSERT INTO sql_query_history
            (dataset_name, query_text, created_at)
            VALUES (?, ?, ?)
        """, (
            dataset_name,
            query_text,
            created_at
        ))


# ==========================================
# LOAD SQL QUERY HISTORY
# ==========================================

def get_query_history():

    initialize_query_history()

    with get_connection() as connection:

        records = connection.execute("""
            SELECT id, dataset_name, query_text, created_at
            FROM sql_query_history
            ORDER BY id DESC
        """).fetchall()

    return [
        {
            "id": row[0],
            "dataset": row[1],
            "query": row[2],
            "time": row[3]
        }
        for row in records
    ]


# ==========================================
# DELETE SELECTED QUERY
# ==========================================

def delete_query_history(history_id):

    initialize_query_history()

    with get_connection() as connection:

        connection.execute("""
            DELETE FROM sql_query_history
            WHERE id = ?
        """, (history_id,))

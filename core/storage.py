
import sqlite3
import hashlib
from pathlib import Path

import pandas as pd


# ==========================================
# DATABASE CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "ai_datapilot.db"


def get_connection():

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    return sqlite3.connect(DB_PATH)


# ==========================================
# CREATE DATABASE TABLES
# ==========================================

def initialize_database():

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS dataset_metadata (
                dataset_name TEXT PRIMARY KEY,
                table_name TEXT NOT NULL,
                row_count INTEGER,
                column_count INTEGER
            )
        """)


# ==========================================
# GENERATE SAFE TABLE NAME
# ==========================================

def generate_table_name(dataset_name):

    unique_hash = hashlib.md5(
        dataset_name.encode("utf-8")
    ).hexdigest()[:12]

    return f"dataset_{unique_hash}"


# ==========================================
# SAVE DATASET
# ==========================================

def save_dataset(dataset_name, df):

    initialize_database()

    table_name = generate_table_name(dataset_name)

    with get_connection() as connection:

        df.to_sql(
            table_name,
            connection,
            if_exists="replace",
            index=False
        )

        connection.execute("""
            INSERT OR REPLACE INTO dataset_metadata
            (dataset_name, table_name, row_count, column_count)
            VALUES (?, ?, ?, ?)
        """, (
            dataset_name,
            table_name,
            len(df),
            len(df.columns)
        ))

    return True


# ==========================================
# LOAD ALL DATASETS
# ==========================================

def load_all_datasets():

    initialize_database()

    datasets = {}

    with get_connection() as connection:

        records = connection.execute("""
            SELECT dataset_name, table_name
            FROM dataset_metadata
        """).fetchall()

        for dataset_name, table_name in records:

            df = pd.read_sql_query(
                f'SELECT * FROM "{table_name}"',
                connection
            )

            datasets[dataset_name] = df

    return datasets


# ==========================================
# DELETE DATASET
# ==========================================

def delete_dataset(dataset_name):

    initialize_database()

    with get_connection() as connection:

        record = connection.execute("""
            SELECT table_name
            FROM dataset_metadata
            WHERE dataset_name = ?
        """, (dataset_name,)).fetchone()

        if record is None:
            return False

        table_name = record[0]

        connection.execute(
            f'DROP TABLE IF EXISTS "{table_name}"'
        )

        connection.execute("""
            DELETE FROM dataset_metadata
            WHERE dataset_name = ?
        """, (dataset_name,))

    return True

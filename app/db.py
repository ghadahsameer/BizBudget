
import sqlite3
from pathlib import Path

# Project and database paths
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "bizbudget.db"
SCHEMA_PATH = Path(__file__).with_name("schema.sql")


def get_db_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db():
    connection = get_db_connection()

    try:
        schema = SCHEMA_PATH.read_text(encoding="utf-8")
        connection.executescript(schema)
        connection.commit()
    finally:
        connection.close()

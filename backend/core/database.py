"""
Thin wrapper so the backend shares the same DB file as the desktop app.
The actual schema lives in core/database.py at the repo root.
"""
import os
import sys

# Allow importing the desktop core from the repo root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from core.database import get_connection, init_db, hash_password  # noqa: F401

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "AuraDB.db")


def get_db():
    """Yield a connection for use in FastAPI dependencies."""
    conn = get_connection(DB_PATH)
    try:
        yield conn
    finally:
        conn.close()

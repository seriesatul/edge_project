# src/database.py
import sqlite3
from datetime import datetime

DB_FILE = "processed_articles.db"

def init_db():
    """Creates the database and table if they don't exist."""
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT UNIQUE NOT NULL,
                processed_at TIMESTAMP NOT NULL
            )
        ''')
        conn.commit()
        print("Database initialized.")

def add_url_to_db(url):
    """Adds a new URL to the database."""
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT OR IGNORE INTO articles (url, processed_at) VALUES (?, ?)",
            (url, datetime.now())
        )
        conn.commit()

def url_is_processed(url):
    """Checks if a URL has already been processed."""
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM articles WHERE url = ?", (url,))
        return cursor.fetchone() is not None
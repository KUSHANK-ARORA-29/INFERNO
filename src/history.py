import sqlite3
from datetime import datetime

class HistoryManager:
    def __init__(self, db_path="conversation.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        try:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()
        finally:
            conn.close()

    def add_message(self, role, content):
        conn = sqlite3.connect(self.db_path)
        try:
            conn.execute(
                "INSERT INTO messages (role, content) VALUES (?, ?)",
                (role, content)
            )
            conn.commit()
        finally:
            conn.close()

    def get_recent(self, limit=10):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            cursor = conn.execute(
                "SELECT role, content FROM messages ORDER BY timestamp ASC LIMIT ?",
                (limit,)
            )
            return [{"role": row["role"], "content": row["content"]} for row in cursor.fetchall()]
        finally:
            conn.close()

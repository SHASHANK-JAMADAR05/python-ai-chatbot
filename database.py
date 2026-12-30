import sqlite3

DB_FILE = "chat.db"

def run_query(sql, values=()):
    connection = sqlite3.connect(DB_FILE)
    with connection:
        rows = connection.execute(sql, values).fetchall()
    connection.close()
    return rows

def init_db():
    run_query("""
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            visitor_id TEXT,
            question TEXT,
            answer TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

def save_chat(visitor_id, question, answer):
    run_query("INSERT INTO conversations (visitor_id, question, answer) VALUES (?, ?, ?)", (visitor_id, question, answer))

def get_chats(visitor_id):
    return run_query("SELECT question, answer, created_at FROM conversations WHERE visitor_id = ? ORDER BY id DESC LIMIT 20", (visitor_id,))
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
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            visitor_id TEXT,
            thread_id TEXT,
            question TEXT,
            answer TEXT,
            is_voice INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)


def save_chat(visitor_id, thread_id, question, answer, is_voice=False):
    run_query(
        "INSERT INTO messages (visitor_id, thread_id, question, answer, is_voice) VALUES (?, ?, ?, ?, ?)",
        (visitor_id, thread_id, question, answer, int(is_voice)),
    )


def get_threads(visitor_id):
    """One row per conversation, newest first. The first question is the title."""
    rows = run_query(
        """
        SELECT first.thread_id, first.question, first.is_voice, latest.created_at
        FROM (
            SELECT MIN(id) AS first_id, MAX(id) AS last_id
            FROM messages WHERE visitor_id = ? GROUP BY thread_id
        ) AS t
        JOIN messages AS first ON first.id = t.first_id
        JOIN messages AS latest ON latest.id = t.last_id
        ORDER BY latest.id DESC LIMIT 50
        """,
        (visitor_id,),
    )
    return [
        {"thread_id": thread_id, "title": question.strip()[:60], "is_voice": bool(is_voice), "updated_at": updated_at}
        for thread_id, question, is_voice, updated_at in rows
    ]


def get_messages(visitor_id, thread_id, limit=50):
    """The latest messages of one conversation, oldest first."""
    rows = run_query(
        "SELECT question, answer FROM messages WHERE visitor_id = ? AND thread_id = ? ORDER BY id DESC LIMIT ?",
        (visitor_id, thread_id, limit),
    )
    return [{"question": question, "answer": answer} for question, answer in reversed(rows)]


def delete_chats(visitor_id):
    run_query("DELETE FROM messages WHERE visitor_id = ?", (visitor_id,))

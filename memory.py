import sqlite3
from config import DB_PATH

conn = sqlite3.connect(DB_PATH)
c = conn.cursor()

# MEMORY LOG
c.execute("""
CREATE TABLE IF NOT EXISTS memory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user TEXT,
    content TEXT
)
""")

# TASKS
c.execute("""
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user TEXT,
    task TEXT,
    priority TEXT,
    status TEXT
)
""")

conn.commit()


def save_memory(user, content):
    c.execute("INSERT INTO memory (user, content) VALUES (?, ?)", (user, content))
    conn.commit()


def get_memory(user):
    c.execute("SELECT content FROM memory WHERE user=? ORDER BY id DESC LIMIT 5", (user,))
    return "\n".join([row[0] for row in c.fetchall()])


# TASK FUNCTIONS

def add_task(user, task, priority="normal"):
    c.execute(
        "INSERT INTO tasks (user, task, priority, status) VALUES (?, ?, ?, 'open')",
        (user, task, priority)
    )
    conn.commit()


def list_tasks(user):
    c.execute("SELECT id, task, priority FROM tasks WHERE user=? AND status='open'", (user,))
    return c.fetchall()


def complete_task(user, task_id):
    c.execute("UPDATE tasks SET status='done' WHERE user=? AND id=?", (user, task_id))
    conn.commit()


def get_priority_tasks(user):
    c.execute("""
        SELECT task, priority FROM tasks 
        WHERE user=? AND status='open'
        ORDER BY 
            CASE priority 
                WHEN 'high' THEN 1 
                WHEN 'normal' THEN 2 
                WHEN 'low' THEN 3 
            END
        LIMIT 3
    """, (user,))
    return c.fetchall()

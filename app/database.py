
import sqlite3
from pathlib import Path


# --------------------------------
# Database Path Configuration
# --------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "tasks.db"


# --------------------------------
# Database Connection
# --------------------------------

def get_connection():

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    return connection


# --------------------------------
# Initialize Database
# --------------------------------

def initialize_db():

    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            task_id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            due_date TEXT,
            due_time TEXT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_reminded_at TEXT,
            priority TEXT DEFAULT 'Medium'
        )
    """)

    # Check existing database columns

    columns = [
        row["name"]
        for row in connection.execute(
            "PRAGMA table_info(tasks)"
        ).fetchall()
    ]

    # Add last_reminded_at if missing

    if "last_reminded_at" not in columns:

        connection.execute(
            "ALTER TABLE tasks ADD COLUMN last_reminded_at TEXT"
        )

    # Add priority if missing

    if "priority" not in columns:

        connection.execute("""
            ALTER TABLE tasks
            ADD COLUMN priority TEXT DEFAULT 'Medium'
        """)

    connection.commit()
    connection.close()

    print("TaskPilot AI database initialized successfully!")

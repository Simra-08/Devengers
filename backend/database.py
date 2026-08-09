import sqlite3
import os

DATABASE_PATH = os.path.join(
    os.path.dirname(__file__),
    "life_admin.db"
)


def get_connection():

    connection = sqlite3.connect(
        DATABASE_PATH
    )

    connection.row_factory = sqlite3.Row

    return connection


def create_tasks_table():

    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS tasks (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            task TEXT NOT NULL,

            description TEXT,

            deadline TEXT,

            date TEXT,

            time TEXT,

            location TEXT,

            amount TEXT,

            category TEXT,

            priority TEXT,

            urgency TEXT,

            confidence REAL,

            source TEXT,

            status TEXT DEFAULT 'Pending',

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()

    # Add newer columns to an older database if necessary
    columns = [
        ("urgency", "TEXT"),
        ("confidence", "REAL"),
    ]

    existing_columns = [
        row["name"]
        for row in connection.execute(
            "PRAGMA table_info(tasks)"
        ).fetchall()
    ]

    for column_name, column_type in columns:

        if column_name not in existing_columns:

            connection.execute(
                f"ALTER TABLE tasks ADD COLUMN {column_name} {column_type}"
            )

    connection.commit()
    connection.close()
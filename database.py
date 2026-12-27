import sqlite3
import os

DATABASE_FOLDER = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "database"
)


def get_database_path(location):
    if location == "LOCAL":
        filename = "local.db"
    elif location == "EDGE":
        filename = "edge.db"
    elif location == "CLOUD":
        filename = "cloud.db"
    else:
        filename = "local.db"

    return os.path.join(DATABASE_FOLDER, filename)


def init_database():
    os.makedirs(DATABASE_FOLDER, exist_ok=True)

    for location in ["LOCAL", "EDGE", "CLOUD"]:
        connection = sqlite3.connect(
            get_database_path(location)
        )

        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                temperature REAL,
                humidity REAL,
                light REAL,
                cpu REAL,
                ram REAL,
                network REAL,
                latency REAL,
                task_size REAL,
                privacy INTEGER,
                decision TEXT,
                execution_location TEXT,
                execution_time_ms REAL
            )
        """)

        connection.commit()
        connection.close()


def save_reading(data):
    location = data["execution_location"]

    connection = sqlite3.connect(
        get_database_path(location)
    )

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO readings (
            temperature,
            humidity,
            light,
            cpu,
            ram,
            network,
            latency,
            task_size,
            privacy,
            decision,
            execution_location,
            execution_time_ms
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["temperature"],
        data["humidity"],
        data["light"],
        data["cpu"],
        data["ram"],
        data["network"],
        data["latency"],
        data["task_size"],
        data["privacy"],
        data["decision"],
        data["execution_location"],
        data["execution_time_ms"]
    ))

    connection.commit()
    connection.close()

def get_history(location=None):
    if location:
        databases = [location]
    else:
        databases = ["LOCAL", "EDGE", "CLOUD"]

    all_rows = []

    for current_location in databases:
        connection = sqlite3.connect(
            get_database_path(current_location)
        )

        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM readings
            ORDER BY timestamp DESC
            LIMIT 50
        """)

        rows = cursor.fetchall()

        all_rows.extend(rows)

        connection.close()

    # Newest records first
    all_rows.sort(
        key=lambda row: row[1],
        reverse=True
    )

    return all_rows[:50]
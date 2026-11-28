import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "measurements.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)

    conn.execute("PRAGMA foreign_keys = ON")

    conn.row_factory = sqlite3.Row

    return conn


def get_columns(conn: sqlite3.Connection, table_name: str) -> list[str]:

    rows = conn.execute(
        "SELECT name FROM pragma_table_info(?)",
        (table_name,)
    ).fetchall()

    return [row["name"] for row in rows]


def insert_row(conn: sqlite3.Connection, table_name: str, data: dict) -> int:

    valid_columns = get_columns(conn, table_name)

    if not valid_columns:
        raise ValueError(f"Unknown table: {table_name}")

    if not data:
        raise ValueError("No data provided")

    unknown_columns = set(data) - set(valid_columns)

    if unknown_columns:
        raise ValueError(f"Unknown columns: {unknown_columns}")

    columns = ", ".join(f'"{column}"' for column in data)
    placeholders = ", ".join(["?"] * len(data))
    values = list(data.values())

    cursor = conn.execute(
        f'INSERT INTO "{table_name}" ({columns}) VALUES ({placeholders})',
        values
    )

    return cursor.lastrowid
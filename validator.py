from datetime import datetime
import sqlite3
import math


def validate_timestamp(value: str) -> None:
    if not isinstance(value, str):
        raise ValueError("Timestamp must be a string")

    try:
        timestamp = datetime.fromisoformat(value)
    except ValueError:
        raise ValueError(f"Invalid timestamp: {value}")

    if timestamp.utcoffset() is None:
        raise ValueError("Timestamp must include timezone")


def validate_row(
    conn: sqlite3.Connection,
    table_name: str,
    data: dict,
    protected_columns: tuple[str, ...] = ()
) -> None:

    if not isinstance(data, dict):
        raise ValueError("Row data must be a dictionary")

    columns = conn.execute(
        "SELECT * FROM pragma_table_info(?)",
        (table_name,)
    ).fetchall()

    if not columns:
        raise ValueError(f"Unknown table: {table_name}")

    schema = {row["name"]: row for row in columns}

    for name, value in data.items():

        if name not in schema:
            raise ValueError(f"Unknown column: {name}")

        column = schema[name]

        if column["pk"] or name in protected_columns:
            raise ValueError(f"Protected column: {name}")

        if value is None:
            continue

        column_type = column["type"].upper()

        if column_type == "TEXT":
            valid = isinstance(value, str)

        elif column_type == "INTEGER":
            valid = type(value) is int

        elif column_type == "REAL":
            valid = (
                type(value) in (int, float)
                and math.isfinite(value)
            )

        else:
            raise ValueError(
                f"Unsupported column type: {column_type}"
            )

        if not valid:
            raise ValueError(f"Invalid data type for {name}")

        if name in (
            "started_at",
            "ended_at",
            "measured_at",
            "captured_at"
        ):
            validate_timestamp(value)
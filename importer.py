import json
import sqlite3
from pathlib import Path
from database import insert_row
from validator import validate_row


def insert_session(
    conn: sqlite3.Connection,
    location_id: int,
    data: dict
) -> int:

    validate_row(
        conn, "MeasurementSession", data,
        ("location_id",)
    )

    return insert_row(
        conn,
        "MeasurementSession",
        {**data, "location_id": location_id}
    )


def insert_speedtest(
    conn: sqlite3.Connection,
    session_id: int,
    data: dict
) -> int:

    validate_row(
        conn, "Speedtest", data,
        ("session_id",)
    )

    return insert_row(
        conn,
        "Speedtest",
        {**data, "session_id": session_id}
    )


def insert_radio_snapshot(
    conn: sqlite3.Connection,
    session_id: int,
    data: dict
) -> int:

    validate_row(
        conn, "RadioSnapshot", data,
        ("session_id",)
    )

    return insert_row(
        conn,
        "RadioSnapshot",
        {**data, "session_id": session_id}
    )


def insert_radio_carrier(
    conn: sqlite3.Connection,
    snapshot_id: int,
    data: dict
) -> int:

    validate_row(
        conn, "RadioCarrier", data,
        ("snapshot_id",)
    )

    return insert_row(
        conn,
        "RadioCarrier",
        {**data, "snapshot_id": snapshot_id}
    )


def import_session(
    conn: sqlite3.Connection,
    location_id: int,
    data: dict
) -> int:

    if conn.in_transaction:
        raise RuntimeError("Transaction already active")

    with conn:
        session_id = insert_session(
            conn,
            location_id,
            data["session"]
        )

        for speedtest in data.get("speedtests", []):
            insert_speedtest(conn, session_id, speedtest)

        for snapshot in data.get("radio_snapshots", []):
            snapshot_id = insert_radio_snapshot(
                conn,
                session_id,
                snapshot["data"]
            )

            for carrier in snapshot.get("carriers", []):
                insert_radio_carrier(
                    conn,
                    snapshot_id,
                    carrier
                )

    return session_id


def import_json(
    conn: sqlite3.Connection,
    file_path: str | Path
) -> int:

    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    return import_session(
        conn,
        data["location_id"],
        data
    )
import sqlite3
from pathlib import Path

import pytest

from importer import import_session


@pytest.fixture
def conn():
    connection = sqlite3.connect(":memory:")
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    schema_path = Path(__file__).parent / "schema.sql"

    connection.executescript(
        schema_path.read_text(encoding="utf-8")
    )

    connection.execute("""
        INSERT INTO Location (location_id, name)
        VALUES (1, 'Test location')
    """)

    connection.commit()

    yield connection

    connection.close()


def test_import_session(conn):

    data = {
        "session": {
            "started_at": "2026-11-28T12:00:00+05:00"
        },
        "speedtests": [
            {
                "measured_at": "2026-11-28T12:01:00+05:00",
                "download_mbps": 100.0,
                "upload_mbps": 20.0
            }
        ],
        "radio_snapshots": [
            {
                "data": {
                    "captured_at": "2026-11-28T12:02:00+05:00"
                },
                "carriers": [
                    {
                        "technology": "LTE",
                        "rsrp_dbm": -85.0
                    }
                ]
            }
        ]
    }

    session_id = import_session(conn, 1, data)

    assert session_id == 1

    for table in (
        "MeasurementSession",
        "Speedtest",
        "RadioSnapshot",
        "RadioCarrier"
    ):
        count = conn.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]

        assert count == 1


def test_invalid_timestamp(conn):

    data = {
        "session": {
            "started_at": "invalid date"
        }
    }

    with pytest.raises(ValueError):
        import_session(conn, 1, data)


def test_protected_column(conn):

    data = {
        "session": {
            "session_id": 100,
            "started_at": "2026-11-28T12:00:00+05:00"
        }
    }

    with pytest.raises(ValueError):
        import_session(conn, 1, data)


def test_rollback(conn):

    data = {
        "session": {
            "started_at": "2026-11-28T12:00:00+05:00"
        },
        "speedtests": [
            {
                "measured_at": "2026-11-28T12:01:00+05:00",
                "download_mbps": 100.0,
                "upload_mbps": 20.0
            },
            {
                "measured_at": "2026-11-28T12:02:00+05:00",
                "download_mbps": -50.0,
                "upload_mbps": 20.0
            }
        ]
    }

    with pytest.raises(sqlite3.IntegrityError):
        import_session(conn, 1, data)

    for table in ("MeasurementSession", "Speedtest"):
        count = conn.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]

        assert count == 0
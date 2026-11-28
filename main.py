from database import get_connection, get_columns
from importer import import_json


def main():
    conn = get_connection()

    try:
        session_id = import_json(
            conn,
            "data/tolebayev.json"
        )

        print(f"Imported session: {session_id}")

    finally:
        conn.close()


if __name__ == "__main__":
    main()
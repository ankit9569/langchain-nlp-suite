"""Print all rows from each SQLite database."""

import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent

DATABASES = {
    "review.db": "reviews",
    "news.db": "newsheadline",
    "spam.db": "spam_classifier",
    "translator.db": "language_translator",
}


def main():
    for db_name, table in DATABASES.items():
        db_path = ROOT / db_name
        print(f"\n=== {db_name} -> {table} ===")
        print(f"path: {db_path}")
        if not db_path.exists():
            print("(file not found)")
            continue

        conn = sqlite3.connect(str(db_path))
        conn.row_factory = sqlite3.Row
        try:
            count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            print(f"rows: {count}")
            rows = conn.execute(
                f"SELECT * FROM {table} ORDER BY id DESC"
            ).fetchall()
            for row in rows:
                print(dict(row))
        finally:
            conn.close()


if __name__ == "__main__":
    main()

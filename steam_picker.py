"""Load Steam game metadata from a CSV file into a local SQLite database."""

from __future__ import annotations

import argparse
import csv
import sqlite3
from decimal import Decimal, InvalidOperation
from pathlib import Path


REQUIRED_COLUMNS = {"title", "genres", "url", "price", "tags"}


def parse_euro_price(value: str | None) -> float | None:
    """Convert a Spanish-style euro price such as `9,75€` to 9.75."""
    if not value:
        return None
    cleaned = value.strip().replace("€", "").replace("\u00a0", "").replace(" ", "")
    if not cleaned:
        return None
    # The dataset uses a comma for decimals and may use periods for thousands.
    cleaned = cleaned.replace(".", "").replace(",", ".")
    try:
        return float(Decimal(cleaned))
    except InvalidOperation as exc:
        raise ValueError(f"Invalid euro price: {value!r}") from exc


def load_csv(csv_path: Path, db_path: Path) -> int:
    """Import games from csv_path and return the number of rows loaded."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    loaded = 0
    with csv_path.open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        columns = set(reader.fieldnames or [])
        missing = REQUIRED_COLUMNS - columns
        if missing:
            names = ", ".join(sorted(missing))
            raise ValueError(f"CSV is missing required columns: {names}")

        with sqlite3.connect(db_path) as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS games (
                    id INTEGER PRIMARY KEY,
                    title TEXT NOT NULL,
                    genres TEXT,
                    description TEXT,
                    url TEXT NOT NULL,
                    price_eur REAL,
                    tags TEXT
                )
                """
            )
            connection.execute("DELETE FROM games")
            for row in reader:
                connection.execute(
                    """
                    INSERT INTO games (title, genres, description, url, price_eur, tags)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        (row.get("title") or "").strip(),
                        (row.get("genres") or "").strip(),
                        (row.get("description") or "").strip(),
                        (row.get("url") or "").strip(),
                        parse_euro_price(row.get("price")),
                        (row.get("tags") or "").strip(),
                    ),
                )
                loaded += 1
    return loaded


def main() -> None:
    parser = argparse.ArgumentParser(description="Load Steam games from CSV into SQLite.")
    parser.add_argument("--csv", type=Path, required=True, help="Path to the Steam CSV file")
    parser.add_argument(
        "--db", type=Path, default=Path("data/steam_games.db"), help="SQLite database path"
    )
    args = parser.parse_args()
    count = load_csv(args.csv, args.db)
    print(f"Loaded {count} games from {args.csv} into {args.db}.")


if __name__ == "__main__":
    main()

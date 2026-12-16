"""CSV import and SQLite access for the Steam catalog."""

import csv
import re
import sqlite3
from decimal import Decimal, InvalidOperation
from pathlib import Path

from game import Game

REQUIRED_COLUMNS = {"title", "genres", "url", "price", "tags", "reviews"}


def parse_euro_price(value):
    """Parse the dataset's Spanish-formatted euro price, or return None."""
    if not value or not value.strip():
        return None
    cleaned = value.strip().replace("€", "").replace("\u00a0", "").replace(" ", "")
    cleaned = cleaned.replace(".", "").replace(",", ".")
    try:
        price = Decimal(cleaned)
    except InvalidOperation as exc:
        raise ValueError(f"Invalid euro price: {value!r}") from exc
    if price < 0:
        raise ValueError(f"Invalid euro price: {value!r}")
    return float(price)


def parse_review_count(value):
    """Extract a localized review count such as '8.679.136 reseñas'."""
    digits = re.sub(r"\D", "", value or "")
    return int(digits) if digits else None


def import_csv(csv_path, db_path):
    """Replace the database contents with valid records from a source CSV."""
    csv_path = Path(csv_path)
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    seen_urls = set()
    games = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
        if missing:
            raise ValueError("CSV is missing required columns: " + ", ".join(sorted(missing)))
        for row in reader:
            url = (row.get("url") or "").strip()
            if (row.get("is_error") or "").strip() == "1" or not url or url in seen_urls:
                continue
            game = Game(
                title=(row.get("title") or "").strip(),
                genres=(row.get("genres") or "").strip(),
                description=(row.get("description") or "").strip(),
                url=url,
                price_eur=parse_euro_price(row.get("price")),
                tags=(row.get("tags") or "").strip(),
                review_count=parse_review_count(row.get("reviews")),
            )
            seen_urls.add(url)
            games.append(game)

    with sqlite3.connect(db_path) as connection:
        connection.execute("DROP TABLE IF EXISTS games")
        connection.execute(
            """CREATE TABLE games (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                genres TEXT NOT NULL,
                description TEXT NOT NULL,
                url TEXT NOT NULL UNIQUE,
                price_eur REAL,
                tags TEXT NOT NULL,
                review_count INTEGER
            )"""
        )
        connection.executemany(
            """INSERT INTO games
                (title, genres, description, url, price_eur, tags, review_count)
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
            [
                (g.title, g.genres, g.description, g.url, g.price_eur, g.tags, g.review_count)
                for g in games
            ],
        )
    return len(games)


class GameRepository:
    """Read game records from one SQLite database file."""

    def __init__(self, db_path):
        """Store the database path and fail clearly if import was not run."""
        self.db_path = Path(db_path)
        if not self.db_path.exists():
            raise FileNotFoundError(
                f"Database not found at {self.db_path}. Import the CSV first."
            )

    def _connect(self):
        """Open a short-lived SQLite connection."""
        return sqlite3.connect(self.db_path)

    @staticmethod
    def _from_row(row):
        """Convert a database row to its domain object."""
        return Game(*row)

    def list_games(self, limit=None):
        """Return games in source order, optionally limited to the first rows."""
        sql = "SELECT title, genres, description, url, price_eur, tags, review_count FROM games ORDER BY id"
        parameters = ()
        if limit is not None:
            sql += " LIMIT ?"
            parameters = (limit,)
        with self._connect() as connection:
            return [self._from_row(row) for row in connection.execute(sql, parameters)]

    def search(self, query, limit=10):
        """Search title and description text without case sensitivity."""
        pattern = f"%{query.casefold()}%"
        sql = """SELECT title, genres, description, url, price_eur, tags, review_count
                 FROM games WHERE lower(title) LIKE ? OR lower(description) LIKE ?
                 ORDER BY title LIMIT ?"""
        with self._connect() as connection:
            rows = connection.execute(sql, (pattern, pattern, limit))
            return [self._from_row(row) for row in rows]

    def count(self):
        """Return the number of games in the database."""
        with self._connect() as connection:
            return connection.execute("SELECT COUNT(*) FROM games").fetchone()[0]

    def count_with_prices(self):
        """Return how many records have a known price."""
        with self._connect() as connection:
            return connection.execute("SELECT COUNT(*) FROM games WHERE price_eur IS NOT NULL").fetchone()[0]

    def count_with_reviews(self):
        """Return how many records have a parsed review count."""
        with self._connect() as connection:
            return connection.execute("SELECT COUNT(*) FROM games WHERE review_count IS NOT NULL").fetchone()[0]

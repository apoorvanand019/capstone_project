"""SQLite persistence layer for country data."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator, Optional

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "countries.db"


class CountryDatabaseManager:
    def __init__(self, db_path: Path | str = DEFAULT_DB_PATH):
        self.db_path = Path(db_path)
        self._create_table()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        """Yield a connection that commits on success and always closes."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def _create_table(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS countries (
                    name TEXT PRIMARY KEY,
                    capital TEXT NOT NULL,
                    population INTEGER NOT NULL,
                    area REAL NOT NULL
                )
                """
            )

    @staticmethod
    def _row_to_dict(row: sqlite3.Row) -> dict:
        return dict(row)

    def create(self, country: dict) -> None:
        """Insert a country. Raises sqlite3.IntegrityError if the name already exists."""
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO countries (name, capital, population, area) VALUES (?, ?, ?, ?)",
                (country["name"], country["capital"], country["population"], country["area"]),
            )

    def read_all(self) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT name, capital, population, area FROM countries ORDER BY name"
            ).fetchall()
        return [self._row_to_dict(r) for r in rows]

    def read_one(self, name: str) -> Optional[dict]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT name, capital, population, area FROM countries WHERE name = ?",
                (name,),
            ).fetchone()
        return self._row_to_dict(row) if row else None

    def update(self, name: str, capital: str, population: int, area: float) -> bool:
        """Update an existing country. Returns False if no such country exists."""
        with self._connect() as conn:
            cursor = conn.execute(
                "UPDATE countries SET capital = ?, population = ?, area = ? WHERE name = ?",
                (capital, population, area, name),
            )
            return cursor.rowcount > 0

    def delete(self, name: str) -> bool:
        """Delete a country. Returns False if no such country exists."""
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM countries WHERE name = ?", (name,))
            return cursor.rowcount > 0

    def clear(self) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM countries")

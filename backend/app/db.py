"""SQLite storage for historical vegetable wholesale prices."""

from __future__ import annotations

import os
import sqlite3
from contextlib import closing
from pathlib import Path

import numpy as np
import pandas as pd

BACKEND_DIR = Path(__file__).resolve().parent.parent
REQUIRED_COLUMNS = {"date", "vegetable", "market", "price_lkr_per_kg"}
VEGETABLES = ("tomato", "carrot", "beans")
MARKETS = ("Dambulla", "Peliyagoda", "Nuwara Eliya")

SCHEMA = """
CREATE TABLE IF NOT EXISTS vegetables (
    id   INTEGER PRIMARY KEY,
    name TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS markets (
    id   INTEGER PRIMARY KEY,
    name TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS market_prices (
    id                INTEGER PRIMARY KEY,
    price_date        TEXT    NOT NULL,            -- ISO date YYYY-MM-DD
    vegetable_id      INTEGER NOT NULL REFERENCES vegetables(id),
    market_id         INTEGER NOT NULL REFERENCES markets(id),
    price_lkr_per_kg  REAL    NOT NULL CHECK (price_lkr_per_kg >= 0),
    UNIQUE (price_date, vegetable_id, market_id)
);

CREATE INDEX IF NOT EXISTS idx_prices_lookup
    ON market_prices (vegetable_id, market_id, price_date);
"""


def default_db_path() -> Path:
    """Database file location. Override with the DB_PATH environment variable."""
    return Path(os.environ.get("DB_PATH", BACKEND_DIR / "data" / "prices.db"))


def get_connection(db_path: str | Path | None = None) -> sqlite3.Connection:
    path = Path(db_path) if db_path else default_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    return conn


def import_prices_csv(source, db_path: str | Path | None = None) -> int:
    """Insert or update rows from a CSV file or file-like object.

    Expected columns: date, vegetable, market, price_lkr_per_kg.
    Returns the number of rows written. Raises ValueError for invalid data.
    """
    try:
        df = pd.read_csv(source)
    except Exception as exc:  # pandas raises several error types
        raise ValueError(f"Could not read CSV: {exc}") from exc

    df.columns = [str(c).strip().lower() for c in df.columns]
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    df = df[list(REQUIRED_COLUMNS)].copy()
    df["vegetable"] = df["vegetable"].astype(str).str.strip().str.lower()
    df["market"] = df["market"].astype(str).str.strip()
    df["market"] = df["market"].str.lower().map({m.lower(): m for m in MARKETS})
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["price_lkr_per_kg"] = pd.to_numeric(df["price_lkr_per_kg"], errors="coerce")

    bad_rows = df[df["date"].isna() | df["price_lkr_per_kg"].isna() | (df["price_lkr_per_kg"] < 0)
                  | ~np.isfinite(df["price_lkr_per_kg"])
                  | ~df["vegetable"].isin(VEGETABLES) | df["market"].isna()]
    if not bad_rows.empty:
        line_numbers = [int(i) + 2 for i in bad_rows.index[:10]]  # +2: header row and 0-based index
        raise ValueError(f"Invalid date, price, vegetable or market on CSV line(s): {line_numbers}")

    df = df.drop_duplicates(subset=["date", "vegetable", "market"], keep="last")

    with closing(get_connection(db_path)) as conn:
        veg_ids = _upsert_names(conn, "vegetables", df["vegetable"].unique())
        market_ids = _upsert_names(conn, "markets", df["market"].unique())
        rows = [
            (
                row.date.date().isoformat(),
                veg_ids[row.vegetable],
                market_ids[row.market],
                float(row.price_lkr_per_kg),
            )
            for row in df.itertuples(index=False)
        ]
        conn.executemany(
            """
            INSERT INTO market_prices (price_date, vegetable_id, market_id, price_lkr_per_kg)
            VALUES (?, ?, ?, ?)
            ON CONFLICT (price_date, vegetable_id, market_id)
            DO UPDATE SET price_lkr_per_kg = excluded.price_lkr_per_kg
            """,
            rows,
        )
        conn.commit()
    return len(rows)


def _upsert_names(conn: sqlite3.Connection, table: str, names) -> dict[str, int]:
    ids = {}
    for name in names:
        conn.execute(f"INSERT OR IGNORE INTO {table} (name) VALUES (?)", (name,))
        row = conn.execute(f"SELECT id FROM {table} WHERE name = ?", (name,)).fetchone()
        ids[name] = row["id"]
    return ids


def list_vegetables(db_path: str | Path | None = None) -> list[str]:
    with closing(get_connection(db_path)) as conn:
        return [r["name"] for r in conn.execute("SELECT name FROM vegetables ORDER BY name")]


def list_markets(db_path: str | Path | None = None) -> list[str]:
    with closing(get_connection(db_path)) as conn:
        return [r["name"] for r in conn.execute("SELECT name FROM markets ORDER BY name")]


def load_series(vegetable: str, market: str, db_path: str | Path | None = None) -> pd.Series:
    """Daily price series for one vegetable and market, indexed by date.

    Returns an empty Series when the combination is not in the database.
    """
    with closing(get_connection(db_path)) as conn:
        rows = conn.execute(
            """
            SELECT p.price_date, p.price_lkr_per_kg
            FROM market_prices p
            JOIN vegetables v ON v.id = p.vegetable_id
            JOIN markets m ON m.id = p.market_id
            WHERE v.name = ? AND m.name = ?
            ORDER BY p.price_date
            """,
            (vegetable.strip().lower(), market.strip()),
        ).fetchall()
    if not rows:
        return pd.Series(dtype=float, name="price_lkr_per_kg")
    index = pd.to_datetime([r["price_date"] for r in rows])
    return pd.Series([r["price_lkr_per_kg"] for r in rows], index=index, name="price_lkr_per_kg")

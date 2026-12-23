"""Import a price CSV into the SQLite database (command-line alternative to the admin API).

Usage (from the backend folder):
    python scripts/import_prices.py data/sample_prices.csv
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import db  # noqa: E402


def main() -> None:
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    path = Path(sys.argv[1])
    if not path.exists():
        sys.exit(f"File not found: {path}")
    try:
        count = db.import_prices_csv(path)
    except ValueError as exc:
        sys.exit(f"Import failed: {exc}")
    print(f"Imported {count} rows into {db.default_db_path()}")


if __name__ == "__main__":
    main()

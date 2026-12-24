import io
import pytest
from app import db

def test_database_initializes_and_lists_empty_catalogue(tmp_path):
    path = tmp_path / "prices.sqlite"
    assert db.list_vegetables(path) == []
    assert db.list_markets(path) == []

def test_valid_csv_import_and_retrieval(tmp_path):
    path = tmp_path / "prices.sqlite"
    csv = io.StringIO("date,vegetable,market,price_lkr_per_kg\n2025-01-01,tomato,Dambulla,120\n")
    assert db.import_prices_csv(csv, path) == 1
    assert db.load_series("tomato", "Dambulla", path).iloc[0] == 120

@pytest.mark.parametrize("row", [
    "2025-01-01,leeks,Dambulla,100",
    "2025-01-01,tomato,Galle,100",
    "not-a-date,tomato,Dambulla,100",
    "2025-01-01,tomato,Dambulla,-1",
    "2025-01-01,tomato,Dambulla,inf",
])
def test_invalid_csv_rows_rejected(tmp_path, row):
    csv = io.StringIO("date,vegetable,market,price_lkr_per_kg\n" + row + "\n")
    with pytest.raises(ValueError):
        db.import_prices_csv(csv, tmp_path / "prices.sqlite")

def test_duplicate_keys_are_upserted(tmp_path):
    path = tmp_path / "prices.sqlite"
    csv = io.StringIO("date,vegetable,market,price_lkr_per_kg\n2025-01-01,tomato,Dambulla,100\n2025-01-01,tomato,Dambulla,125\n")
    assert db.import_prices_csv(csv, path) == 1
    assert db.load_series("tomato", "Dambulla", path).iloc[0] == 125

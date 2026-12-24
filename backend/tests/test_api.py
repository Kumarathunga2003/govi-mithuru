import io

import pytest
from fastapi.testclient import TestClient

from scripts.generate_sample_data import generate


@pytest.fixture()
def client(tmp_path, monkeypatch):
    """Each test gets its own empty SQLite file, loaded with a small synthetic dataset."""
    from app import db, main

    db_file = tmp_path / "test.db"
    monkeypatch.setenv("DB_PATH", str(db_file))
    monkeypatch.setenv("ADMIN_KEY", "test-key")

    data = generate(start="2025-01-01", end="2025-06-30")
    db.import_prices_csv(io.BytesIO(data.to_csv(index=False).encode()), db_file)
    return TestClient(main.app)


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_catalogue_lists(client):
    assert client.get("/api/vegetables").json()["vegetables"] == ["beans", "carrot", "tomato"]
    assert "Dambulla" in client.get("/api/markets").json()["markets"]


def test_prices_endpoint(client):
    body = client.get("/api/prices", params={"vegetable": "tomato", "market": "Dambulla"}).json()
    assert len(body["prices"]) == 181
    assert body["prices"][0]["date"] == "2025-01-01"


def test_forecast_returns_estimates_with_disclaimer(client):
    response = client.get(
        "/api/forecast", params={"vegetable": "tomato", "market": "Dambulla", "model": "naive"}
    )
    assert response.status_code == 200
    body = response.json()
    assert len(body["forecasts"]) == 7
    assert all(f["label"] == "estimate" for f in body["forecasts"])
    assert "Advisory" in body["disclaimer"]


def test_unknown_market_returns_404(client):
    response = client.get("/api/forecast", params={"vegetable": "tomato", "market": "Nowhere"})
    assert response.status_code == 404


def test_unknown_model_returns_422(client):
    response = client.get(
        "/api/forecast", params={"vegetable": "tomato", "market": "Dambulla", "model": "xgboost"}
    )
    assert response.status_code == 422


def test_evaluation_endpoint(client):
    body = client.get("/api/evaluation", params={"vegetable": "carrot", "market": "Peliyagoda"}).json()
    assert set(body["results"]) == {"naive", "random_forest", "gradient_boosting"}


def test_selling_comparison_ranks_markets(client):
    payload = {
        "vegetable": "tomato",
        "quantity_kg": 500,
        "forecast_day": 3,
        "model": "naive",
        "markets": [
            {"market": "Dambulla", "transport_cost_lkr": 5000},
            {"market": "Peliyagoda", "transport_cost_lkr": 12000},
            {"market": "Nuwara Eliya", "transport_cost_lkr": 8000},
        ],
    }
    body = client.post("/api/selling-comparison", json=payload).json()
    assert body["best_market"] in {"Dambulla", "Peliyagoda", "Nuwara Eliya"}
    assert body["recommended_market"] == body["best_market"]
    assert body["recommended_market_display"] in {
        "Dambulla", "Peliyagoda/Manning", "Nuwara Eliya"
    }
    assert body["expected_net_lkr"] >= 0
    assert body["advisory"] == body["disclaimer"]
    assert "income_advantage_lkr" in body
    assert len(body["comparison"]) == 3
    assert all("market_display" in row for row in body["comparison"])
    nets = [row["net_lkr"] for row in body["comparison"]]
    assert nets == sorted(nets, reverse=True)


def test_selling_comparison_validates_input(client):
    response = client.post(
        "/api/selling-comparison",
        json={"vegetable": "tomato", "quantity_kg": 0, "forecast_day": 1, "markets": []},
    )
    assert response.status_code == 422


def test_admin_import_requires_key(client):
    csv = b"date,vegetable,market,price_lkr_per_kg\n2025-07-01,tomato,Dambulla,210\n"
    response = client.post("/api/admin/import", files={"file": ("p.csv", csv, "text/csv")})
    assert response.status_code == 401


def test_admin_import_with_key_updates_data(client):
    csv = b"date,vegetable,market,price_lkr_per_kg\n2025-07-01,tomato,Dambulla,210\n"
    response = client.post(
        "/api/admin/import",
        headers={"X-Admin-Key": "test-key"},
        files={"file": ("p.csv", csv, "text/csv")},
    )
    assert response.status_code == 200
    assert response.json()["rows_imported"] == 1


def test_admin_import_rejects_bad_csv(client):
    csv = b"date,vegetable,market\n2025-07-01,tomato,Dambulla\n"
    response = client.post(
        "/api/admin/import",
        headers={"X-Admin-Key": "test-key"},
        files={"file": ("bad.csv", csv, "text/csv")},
    )
    assert response.status_code == 400
    assert "price_lkr_per_kg" in response.json()["detail"]


def test_import_disabled_without_admin_key(client, monkeypatch):
    monkeypatch.delenv("ADMIN_KEY")
    csv = b"date,vegetable,market,price_lkr_per_kg\n2025-07-01,tomato,Dambulla,210\n"
    response = client.post("/api/admin/import", headers={"X-Admin-Key": "change-me-admin-key"},
                           files={"file": ("p.csv", csv, "text/csv")})
    assert response.status_code == 401


@pytest.mark.parametrize("row", ["tomato,Dambulla,inf", "leeks,Dambulla,200", "tomato,Galle,200"])
def test_import_rejects_out_of_scope_rows(client, row):
    csv = f"date,vegetable,market,price_lkr_per_kg\n2025-07-01,{row}\n".encode()
    response = client.post("/api/admin/import", headers={"X-Admin-Key": "test-key"},
                           files={"file": ("p.csv", csv, "text/csv")})
    assert response.status_code == 400


def test_range_has_one_error_per_day(client):
    from app import db, forecasting
    series = db.load_series("tomato", "Dambulla")
    errors = forecasting.horizon_rmse(series, "naive")
    assert len(errors) == 7 and all(e > 0 for e in errors)

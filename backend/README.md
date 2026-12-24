# Backend: Vegetable Price Forecasting API

Python 3.10+ · FastAPI · SQLite · pandas · scikit-learn

## Folder structure

```
backend/
├── app/
│   ├── main.py          # FastAPI routes and request validation
│   ├── forecasting.py   # Naive baseline, Random Forest, Gradient Boosting; evaluation
│   ├── revenue.py       # Net proceeds and market comparison
│   └── db.py            # SQLite schema, CSV import, data queries
├── scripts/
│   ├── generate_sample_data.py   # Creates SYNTHETIC sample CSV
│   └── import_prices.py          # Command-line CSV import
├── tests/
│   ├── test_forecasting.py
│   ├── test_revenue.py
│   └── test_api.py
├── data/                # sample CSV and the SQLite file (created on first run)
├── requirements.txt
├── pytest.ini
└── README.md
```

## Install and run

```bash
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python scripts/generate_sample_data.py          # optional synthetic data
python scripts/import_prices.py data/sample_prices.csv

export ADMIN_KEY="choose-a-secret"              # Windows: set ADMIN_KEY=...
uvicorn app.main:app --reload
```

- Swagger UI: http://localhost:8000/docs
- Full endpoint reference: `../Documents/05_API_Documentation.md`

## Importing real data

Prepare a CSV with these columns (names are case-insensitive):

```csv
date,vegetable,market,price_lkr_per_kg
2025-01-01,tomato,Dambulla,215.00
```

Import with the command line (`python scripts/import_prices.py <file>`) or the admin endpoint:

```bash
curl -X POST http://localhost:8000/api/admin/import \
  -H "X-Admin-Key: $ADMIN_KEY" -F "file=@my_prices.csv"
```

Re-importing an existing date, vegetable and market updates that row. Invalid rows are rejected with their CSV line numbers, and nothing is written.

## Method summary

- **Features:** lags 1, 2, 3 and 7 days, the 7-day mean of earlier prices, and day of week. Every feature uses past values only.
- **Forecast:** recursive one-day models applied for days 1–7. Each predicted day feeds the next.
- **Evaluation:** chronological split. The last 20 % of days form the test set. Reports MAE, RMSE and MAPE (MAPE only where prices are positive).
- **Revenue:** `net = quantity_kg × predicted LKR/kg − transport_cost_lkr`.

## Running tests

```bash
pytest -v
```

The tests use a temporary database, so they never touch `data/prices.db`.


## Root-level Windows command

From the repository root with the virtual environment activated:

```powershell
$env:PYTHONPATH = "$PWD\backend"
python -m uvicorn app.main:app --app-dir backend --reload
```

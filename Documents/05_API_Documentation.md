# Govi Mithuru Backend API Documentation

**Service:** FastAPI  
**Default base URL:** `http://127.0.0.1:8000`  
**Interactive Swagger UI:** `http://127.0.0.1:8000/docs`  
**OpenAPI schema:** `http://127.0.0.1:8000/openapi.json`

The API is consumed by the Streamlit frontend. Prices and forecasts use LKR per kilogram (LKR/kg). Gross proceeds, net proceeds and transport costs use LKR. The service returns estimates, not guaranteed prices or profits.

## 1. Endpoint summary

| Method | Endpoint | Purpose | Access |
|---|---|---|---|
| GET | `/health` | Health check | Public |
| GET | `/api/vegetables` | List vegetables present in the database | Public |
| GET | `/api/markets` | List markets present in the database | Public |
| GET | `/api/prices` | Retrieve observed price history | Public |
| GET | `/api/forecast` | Generate a 1–7 day price forecast | Public |
| GET | `/api/evaluation` | Return chronological model evaluation metrics | Public |
| POST | `/api/selling-comparison` | Forecast supplied markets and rank estimated net proceeds | Public |
| POST | `/api/admin/import` | Import/update prices from CSV | Administrator key required |

## 2. Supported values

- Vegetables: `tomato`, `carrot`, `beans`.
- Canonical markets: `Dambulla`, `Peliyagoda`, `Nuwara Eliya`.
- Farmer-facing display alias: `Peliyagoda/Manning` maps to canonical `Peliyagoda` in market-insights display logic.
- Forecast models: `naive`, `random_forest`, `gradient_boosting`.
- Forecast horizon: integer `days` from 1 through 7.

## 3. Endpoint details

### GET `/health`

No parameters. Returns service status, for example:

```json
{"status":"ok"}
```

### GET `/api/vegetables`

No parameters. Returns the sorted vegetable names available in the database:

```json
{"vegetables":["beans","carrot","tomato"]}
```

### GET `/api/markets`

No parameters. Returns the sorted canonical market names available in the database:

```json
{"markets":["Dambulla","Nuwara Eliya","Peliyagoda"]}
```

### GET `/api/prices`

| Query parameter | Type | Required | Description |
|---|---|---|---|
| `vegetable` | string | Yes | Supported vegetable name |
| `market` | string | Yes | Canonical market name |

Example: `GET /api/prices?vegetable=tomato&market=Dambulla`

Returns `vegetable`, `market` and a `prices` array. Each price item contains `date` (`YYYY-MM-DD`) and `price_lkr_per_kg` (number). These are observed records, not forecasts.

### GET `/api/forecast`

| Query parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `vegetable` | string | Yes | — | Supported vegetable |
| `market` | string | Yes | — | Canonical market |
| `model` | string | No | `random_forest` | `naive`, `random_forest` or `gradient_boosting` |
| `days` | integer | No | `7` | Forecast horizon, 1–7 |

Example: `GET /api/forecast?vegetable=tomato&market=Dambulla&model=random_forest&days=7`

Returns the selected crop, market and model; the last observed date and price; a `forecasts` array containing date, `predicted_price_lkr_per_kg`, `lower_estimate`, `upper_estimate` and label `estimate`; and a disclaimer. The estimate bands are RMSE-based guidance, not statistical confidence intervals.

### GET `/api/evaluation`

| Query parameter | Type | Required | Description |
|---|---|---|---|
| `vegetable` | string | Yes | Supported vegetable |
| `market` | string | Yes | Canonical market |

Example: `GET /api/evaluation?vegetable=tomato&market=Dambulla`

Returns the crop/market and chronological holdout evaluation results for the forecasting models. Metrics include MAE and RMSE; MAPE is calculated only where actual prices are positive.

### POST `/api/selling-comparison`

Content type: `application/json`.

Request fields:

| Field | Type | Validation / meaning |
|---|---|---|
| `vegetable` | string | Supported vegetable |
| `quantity_kg` | number | Greater than zero |
| `forecast_day` | integer | 1–7 days ahead |
| `model` | string | Optional; defaults to `random_forest` |
| `markets` | array | At least one market option |
| `markets[].market` | string | Canonical supported market |
| `markets[].transport_cost_lkr` | number | Zero or greater |

Example request:

```json
{
  "vegetable": "tomato",
  "quantity_kg": 500,
  "forecast_day": 3,
  "model": "random_forest",
  "markets": [
    {"market": "Dambulla", "transport_cost_lkr": 5000},
    {"market": "Peliyagoda", "transport_cost_lkr": 12000},
    {"market": "Nuwara Eliya", "transport_cost_lkr": 7000}
  ]
}
```

The response contains request context plus `best_market`, `recommended_market`, `recommended_market_display`, `predicted_price_lkr_per_kg`, `expected_gross_lkr`, `expected_transport_lkr`, `expected_net_lkr`, `second_best_market`, `second_best_market_display`, `income_advantage_lkr`, `comparison`, `markets_compared`, `advisory` and `disclaimer`. `income_advantage_lkr` is `null` if only one market is compared. The legacy `best_market` field is retained for compatibility.

Calculation:

- `gross_lkr = quantity_kg × predicted_price_lkr_per_kg`
- `net_lkr = gross_lkr − transport_cost_lkr`
- `income_advantage_lkr = best_market_net_lkr − second_best_market_net_lkr`

Only the markets supplied in the request are compared. If a selected market has no usable history, the endpoint returns an error rather than inventing a price.

### POST `/api/admin/import`

Administrator-only multipart upload. The request must include:

- Header: `X-Admin-Key: <configured secret>`
- Form file field: `file`
- CSV headers: `date,vegetable,market,price_lkr_per_kg`

Example CSV:

```csv
date,vegetable,market,price_lkr_per_kg
2025-01-01,tomato,Dambulla,215.00
```

Example PowerShell setup and request:

```powershell
$env:ADMIN_KEY = "your-strong-secret"
curl.exe -X POST "http://127.0.0.1:8000/api/admin/import" `
  -H "X-Admin-Key: $env:ADMIN_KEY" `
  -F "file=@backend/data/sample_prices.csv"
```

The API returns `rows_imported` and `filename`. Import is disabled when `ADMIN_KEY` is not configured. Never commit the key to GitHub. The sample CSV is synthetic demonstration data, not official HARTI data.

## 4. Error responses

| HTTP status | Meaning / typical cause |
|---|---|
| 400 | CSV could not be validated/imported |
| 401 | Missing or invalid `X-Admin-Key` |
| 404 | No price history for the requested vegetable/market |
| 422 | Invalid query/body values, unsupported model, insufficient history or invalid selling scenario |

FastAPI validation errors use its standard JSON `detail` response. Error wording may vary by validation failure.

## 5. Security and operational notes

- Keep `ADMIN_KEY` in the local/server environment, not in source code or committed files.
- The current prototype has no farmer account/login system.
- The API uses SQLite through `backend/app/db.py`; its schema is defined in that module's `SCHEMA` string.
- The default service is intended for local development. Configure appropriate network and deployment security before exposing it publicly.

## 6. Limitations

Forecasts and market comparisons are advisory estimates. Real prices, demand, quality, spoilage, handling, market access and other costs may change outcomes. The bundled dataset is synthetic and must not be represented as live or official market data.

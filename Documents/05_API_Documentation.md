# API Documentation

Base URL: `http://localhost:8000`. Interactive OpenAPI documentation: `/docs`.

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Service health |
| GET | `/api/vegetables` | Available vegetables from the database |
| GET | `/api/markets` | Available markets from the database |
| GET | `/api/prices?vegetable=tomato&market=Dambulla` | Observed historical prices |
| GET | `/api/forecast?vegetable=tomato&market=Dambulla&model=naive&days=7` | 1–7 day price forecast |
| GET | `/api/evaluation?vegetable=tomato&market=Dambulla` | Chronological holdout MAE/RMSE/MAPE |
| POST | `/api/selling-comparison` | Forecast each selected market and rank estimated net proceeds |
| POST | `/api/admin/import` | Admin-only CSV import |

## Selling comparison request

```json
{
  "vegetable": "tomato",
  "quantity_kg": 500,
  "forecast_day": 3,
  "model": "random_forest",
  "markets": [
    {"market": "Dambulla", "transport_cost_lkr": 5000},
    {"market": "Peliyagoda", "transport_cost_lkr": 12000}
  ]
}
```

Supported models: `naive`, `random_forest`, `gradient_boosting`. Forecast horizon must be 1–7 days. Quantity must be positive; transport costs must be non-negative.

The selling comparison returns `best_market` and a `comparison` array containing predicted price, gross proceeds, transport cost and net proceeds. Calculation: `gross = quantity_kg × predicted_price`; `net = gross − transport_cost`.

## Administration

Set a non-default `ADMIN_KEY` environment variable before starting the API. Send it as `X-Admin-Key`. Import is disabled if the variable is unset. CSV headers: `date,vegetable,market,price_lkr_per_kg`.

## Limitations

Forecasts and proceeds are advisory estimates, not guaranteed prices or profits. Forecast uncertainty bands are rough RMSE-based ranges, not statistical confidence intervals. Actual outcomes depend on demand, quality, spoilage, access and other costs.

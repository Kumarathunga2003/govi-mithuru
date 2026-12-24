# Frontend: Streamlit Farmer Dashboard

The frontend is a Streamlit app that calls the FastAPI backend over HTTP. It has no database or model code of its own.

## Screens

| Tab | Purpose | Backend endpoints used |
|---|---|---|
| Price history | Chart of observed prices for a vegetable and market | `/api/vegetables`, `/api/markets`, `/api/prices` |
| Forecast | 7-day estimates with bands, plus model accuracy table | `/api/forecast`, `/api/evaluation` |
| Selling comparison | Enter harvest quantity and transport cost per market; see net proceeds and the best market | `/api/selling-comparison` |
| Administrator | Upload a price CSV (needs the admin key) | `/api/admin/import` |

## Run

1. Start the backend (see `../backend/README.md`) on port 8000.
2. In this folder (or from the repository root using `python -m streamlit run frontend/app.py`):

```bash
pip install -r requirements.txt
streamlit run app.py
```

Open http://localhost:8501. If the backend is elsewhere, set `BACKEND_URL`:

```bash
BACKEND_URL=http://192.168.1.10:8000 streamlit run app.py    # Windows: set BACKEND_URL=...
```

## Notes

- Every forecast is labelled as an estimate with the disclaimer shown beneath it.
- The bands are the model's test-set RMSE above and below the forecast. They are rough guides, not statistical confidence intervals.


The selling-comparison tab renders the reusable overview from `components/dashboard_overview.py`. Its API response is provided by the backend market-insights integration.

"""FastAPI backend for the Vegetable Market Price Forecasting system.

Run from the backend folder:  uvicorn app.main:app --reload
Interactive API docs:         http://localhost:8000/docs
"""

from __future__ import annotations

import os
from typing import Annotated, Literal

from fastapi import FastAPI, Header, HTTPException, Query, UploadFile
from pydantic import BaseModel, Field

from app import db, forecasting, revenue
from app.market_insights import recommend_selling_market

DISCLAIMER = (
    "Advisory estimates only. Forecasts are not guaranteed prices or profits. "
    "Actual prices depend on quality, spoilage, market access and other costs."
)

app = FastAPI(
    title="Vegetable Market Price Forecasting API",
    version="1.0.0",
    description="Forecasts short-term wholesale vegetable prices in LKR/kg and compares "
    "expected net selling proceeds across markets.",
)

ModelName = Literal["naive", "random_forest", "gradient_boosting"]


# ---------- request bodies ----------

class MarketOption(BaseModel):
    market: str = Field(..., examples=["Dambulla"])
    transport_cost_lkr: float = Field(..., ge=0, examples=[5000])


class ComparisonRequest(BaseModel):
    vegetable: str = Field(..., examples=["tomato"])
    quantity_kg: float = Field(..., gt=0, examples=[500])
    forecast_day: int = Field(..., ge=1, le=7, description="Days ahead, 1 to 7")
    model: ModelName = "random_forest"
    markets: list[MarketOption] = Field(..., min_length=1)


# ---------- helpers ----------

def _load_or_404(vegetable: str, market: str):
    series = db.load_series(vegetable, market)
    if series.empty:
        raise HTTPException(404, f"No price data for '{vegetable}' in '{market}'.")
    try:
        return forecasting.clean_series(series)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


def _require_admin(key: str | None) -> None:
    expected = os.environ.get("ADMIN_KEY")  # no default: import stays off until set
    if not expected or key != expected:
        raise HTTPException(401, "Missing or invalid X-Admin-Key header.")


# ---------- endpoints ----------

@app.get("/health", tags=["System"])
def health():
    return {"status": "ok"}


@app.get("/api/vegetables", tags=["Catalogue"])
def get_vegetables():
    return {"vegetables": db.list_vegetables()}


@app.get("/api/markets", tags=["Catalogue"])
def get_markets():
    return {"markets": db.list_markets()}


@app.get("/api/prices", tags=["Prices"])
def get_prices(
    vegetable: Annotated[str, Query(examples=["tomato"])],
    market: Annotated[str, Query(examples=["Dambulla"])],
):
    """Historical observed daily wholesale prices."""
    series = db.load_series(vegetable, market)
    if series.empty:
        raise HTTPException(404, f"No price data for '{vegetable}' in '{market}'.")
    return {
        "vegetable": vegetable,
        "market": market,
        "prices": [
            {"date": d.date().isoformat(), "price_lkr_per_kg": float(p)}
            for d, p in series.items()
        ],
    }


@app.get("/api/evaluation", tags=["Forecasting"])
def get_evaluation(
    vegetable: str,
    market: str,
):
    """Out-of-sample MAE, RMSE and MAPE for each model on the chronological test set."""
    series = _load_or_404(vegetable, market)
    return {"vegetable": vegetable, "market": market, **forecasting.evaluate_models(series)}


@app.get("/api/forecast", tags=["Forecasting"])
def get_forecast(
    vegetable: str,
    market: str,
    model: ModelName = "random_forest",
    days: int = Query(7, ge=1, le=7),
):
    """Predicted LKR/kg for 1 to 7 days after the latest observation.

    `lower_estimate` and `upper_estimate` are approximate bands: predicted price
    minus or plus the model's test-set RMSE for that number of days ahead. They are not statistical intervals.
    """
    series = _load_or_404(vegetable, market)
    try:
        predicted = forecasting.forecast(series, model, days)
        errors = forecasting.horizon_rmse(series, model)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc

    rows = []
    for item, rmse in zip(predicted.to_dict(orient="records"), errors):
        price = item["predicted_price_lkr_per_kg"]
        rows.append(
            {
                "date": item["date"],
                "predicted_price_lkr_per_kg": price,
                "lower_estimate": round(max(price - rmse, 0), 2),
                "upper_estimate": round(price + rmse, 2),
                "label": "estimate",
            }
        )
    return {
        "vegetable": vegetable,
        "market": market,
        "model": model,
        "last_observed_date": series.index[-1].date().isoformat(),
        "last_observed_price_lkr_per_kg": float(series.iloc[-1]),
        "forecasts": rows,
        "disclaimer": DISCLAIMER,
    }


@app.post("/api/selling-comparison", tags=["Decision support"])
def selling_comparison(body: ComparisonRequest):
    """Forecast the price in each market and rank markets by estimated net proceeds."""
    options = []
    for option in body.markets:
        series = _load_or_404(body.vegetable, option.market)
        predicted = forecasting.forecast(series, body.model, body.forecast_day)
        price = float(predicted["predicted_price_lkr_per_kg"].iloc[-1])
        options.append(
            {
                "market": option.market,
                "predicted_price": price,
                "transport_cost": option.transport_cost_lkr,
            }
        )
    try:
        # Member 1's decision-support module reuses revenue.compare_markets()
        # and adds display names, income advantage and advisory wording.
        result = recommend_selling_market(body.quantity_kg, options)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc

    # Preserve the established API fields used by existing clients while
    # exposing the richer recommendation fields for the dashboard.
    return {
        "vegetable": body.vegetable,
        "quantity_kg": body.quantity_kg,
        "forecast_day": body.forecast_day,
        "model": body.model,
        "best_market": result["recommended_market"],
        **result,
        "disclaimer": result["advisory"],
    }


@app.post("/api/admin/import", tags=["Administration"])
async def admin_import(
    file: UploadFile,
    x_admin_key: Annotated[str | None, Header()] = None,
):
    """Import or update historical prices from a CSV file (administrator only).

    CSV columns: date, vegetable, market, price_lkr_per_kg.
    """
    _require_admin(x_admin_key)
    try:
        rows = db.import_prices_csv(file.file)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    return {"rows_imported": rows, "filename": file.filename}

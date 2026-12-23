"""Price forecasting: naive baseline, Random Forest and Gradient Boosting.

Forecasts are made recursively: a one-day model is applied repeatedly so
that predictions for days 1-7 are produced from past observations and
earlier predictions only. Evaluation uses a chronological split so that
no future data is used for training.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor

MODEL_NAMES = ("naive", "random_forest", "gradient_boosting")
LAGS = (1, 2, 3, 7)
ROLL_WINDOW = 7
FEATURES = [f"lag_{lag}" for lag in LAGS] + ["roll_mean_7", "day_of_week"]
TEST_FRACTION = 0.2
MIN_SERIES_LENGTH = 60  # needs enough history for lags, rolling mean and training
MAX_FORECAST_DAYS = 7


def clean_series(series: pd.Series) -> pd.Series:
    """Sort by date, fill a daily calendar and interpolate short gaps."""
    if series.empty:
        raise ValueError("No price history for this vegetable and market.")
    s = series.astype(float).sort_index()
    s.index = pd.DatetimeIndex(s.index)
    s = s[~s.index.duplicated(keep="last")].asfreq("D")
    s = s.interpolate(limit=7, limit_direction="both").dropna()
    if len(s) < MIN_SERIES_LENGTH:
        raise ValueError(f"At least {MIN_SERIES_LENGTH} days of clean history are required.")
    return s


def build_supervised(series: pd.Series) -> pd.DataFrame:
    """One row per day: features use only values from earlier days."""
    frame = pd.DataFrame({"target": series.astype(float)})
    for lag in LAGS:
        frame[f"lag_{lag}"] = series.shift(lag)
    frame["roll_mean_7"] = series.shift(1).rolling(ROLL_WINDOW).mean()
    frame["day_of_week"] = series.index.dayofweek
    return frame.dropna()


def feature_row(history: list[float], date: pd.Timestamp) -> pd.DataFrame:
    """Feature vector for predicting `date`, given all earlier prices in `history`."""
    row = {f"lag_{lag}": history[-lag] for lag in LAGS}
    row["roll_mean_7"] = float(np.mean(history[-ROLL_WINDOW:]))
    row["day_of_week"] = date.dayofweek
    return pd.DataFrame([row], columns=FEATURES)


def make_estimator(model_name: str):
    if model_name == "random_forest":
        return RandomForestRegressor(n_estimators=200, min_samples_leaf=2, random_state=42)
    if model_name == "gradient_boosting":
        return GradientBoostingRegressor(
            n_estimators=200, learning_rate=0.05, max_depth=3, random_state=42
        )
    raise ValueError(f"Unknown model: {model_name}")


def _metrics(y_true, y_pred) -> dict:
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    errors = y_true - y_pred
    positive = y_true > 0
    mape = float(np.mean(np.abs(errors[positive]) / y_true[positive]) * 100) if positive.any() else None
    return {
        "mae": round(float(np.mean(np.abs(errors))), 2),
        "rmse": round(float(np.sqrt(np.mean(errors**2))), 2),
        "mape_percent": round(mape, 2) if mape is not None else None,
        "test_days": int(len(y_true)),
    }


def split_date(series: pd.Series) -> pd.Timestamp:
    """First date of the chronological test set (last 20 % of days)."""
    return series.index[int(len(series) * (1 - TEST_FRACTION))]


def evaluate_models(series: pd.Series) -> dict:
    """Compare all models on the chronological hold-out set.

    Returns metrics per model. Test predictions are one-day-ahead, using
    actual past prices, as in the proposal's evaluation design.
    """
    series = clean_series(series)
    cutoff = split_date(series)
    frame = build_supervised(series)
    train = frame[frame.index < cutoff]
    test = frame[frame.index >= cutoff]

    results = {"naive": _metrics(test["target"], test["lag_1"])}
    for name in ("random_forest", "gradient_boosting"):
        model = make_estimator(name).fit(train[FEATURES], train["target"])
        results[name] = _metrics(test["target"], model.predict(test[FEATURES]))
    return {"split_date": cutoff.date().isoformat(), "results": results}


def horizon_rmse(series: pd.Series, model_name: str) -> list[float]:
    """RMSE for 1..7 days ahead, replaying the recursive forecast over the test period."""
    series = clean_series(series)
    cutoff = split_date(series)
    values = [float(v) for v in series.values]
    start = series.index.get_loc(cutoff)
    origins = range(start, len(values) - MAX_FORECAST_DAYS + 1)
    if len(origins) == 0:
        raise ValueError("Not enough test data to estimate the forecast range.")
    model = None
    if model_name != "naive":
        frame = build_supervised(series)
        frame = frame[frame.index < cutoff]
        model = make_estimator(model_name).fit(frame[FEATURES], frame["target"])
    histories = [values[:i] for i in origins]
    errors = []
    for step in range(MAX_FORECAST_DAYS):
        if model is None:
            preds = [h[-1] for h in histories]
        else:
            rows = pd.concat([feature_row(h, series.index[i + step]) for h, i in zip(histories, origins)])
            preds = model.predict(rows)
        actual = np.array([values[i + step] for i in origins])
        errors.append(float(np.sqrt(np.mean((actual - np.asarray(preds)) ** 2))))
        for h, p in zip(histories, preds):
            h.append(float(p))
    return errors


def forecast(series: pd.Series, model_name: str, days: int = MAX_FORECAST_DAYS) -> pd.DataFrame:
    """Predict the price for each of the next `days` days after the last observation."""
    if model_name not in MODEL_NAMES:
        raise ValueError(f"Unknown model: {model_name}")
    if not 1 <= days <= MAX_FORECAST_DAYS:
        raise ValueError(f"days must be between 1 and {MAX_FORECAST_DAYS}")

    series = clean_series(series)
    last_date = series.index[-1]
    dates = [last_date + pd.Timedelta(days=h) for h in range(1, days + 1)]

    if model_name == "naive":
        predictions = [float(series.iloc[-1])] * days
    else:
        frame = build_supervised(series)
        model = make_estimator(model_name).fit(frame[FEATURES], frame["target"])
        history = [float(v) for v in series.values]
        predictions = []
        for date in dates:
            value = float(model.predict(feature_row(history, date))[0])
            history.append(value)  # later steps build on this prediction
            predictions.append(value)

    return pd.DataFrame(
        {"date": [d.date().isoformat() for d in dates],
         "predicted_price_lkr_per_kg": np.round(predictions, 2)}
    )

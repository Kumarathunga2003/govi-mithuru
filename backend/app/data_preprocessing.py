"""Data preparation helpers for chronological vegetable-price forecasting."""
from __future__ import annotations
import pandas as pd

LAGS = (1, 2, 3, 7)
ROLLING_WINDOW = 7

def prepare_price_series(series: pd.Series, *, duplicate_policy: str = "last") -> pd.Series:
    """Sort dates, resolve duplicate dates explicitly, and preserve missing values.

    Interpolation is deliberately not performed here; callers can assess gaps
    before deciding how to handle them.
    """
    if not isinstance(series, pd.Series):
        raise TypeError("series must be a pandas Series")
    if duplicate_policy not in {"first", "last", "mean", "raise"}:
        raise ValueError("duplicate_policy must be first, last, mean, or raise")
    if series.empty:
        return pd.Series(dtype="float64", name=series.name)
    result = series.copy()
    result.index = pd.to_datetime(result.index, errors="raise")
    result = pd.to_numeric(result, errors="coerce").sort_index()
    if result.index.has_duplicates:
        if duplicate_policy == "raise":
            raise ValueError("Duplicate observation dates were found.")
        if duplicate_policy == "mean":
            result = result.groupby(level=0).mean()
        else:
            result = result[~result.index.duplicated(keep=duplicate_policy)]
    return result.astype(float).rename(series.name)

def assess_missing_values(series: pd.Series) -> dict:
    """Report observed and missing calendar dates without inventing values."""
    if series.empty:
        return {"observed_rows": 0, "calendar_days": 0, "missing_days": 0, "missing_dates": []}
    s = prepare_price_series(series)
    calendar = pd.date_range(s.index.min(), s.index.max(), freq="D")
    missing = calendar.difference(s.index.union(s.dropna().index))
    missing = missing.union(s.index[s.isna()])
    return {
        "observed_rows": int(len(s)),
        "calendar_days": int(len(calendar)),
        "missing_days": int(len(missing)),
        "missing_dates": [d.date().isoformat() for d in missing.sort_values()],
    }

def make_past_only_features(series: pd.Series) -> pd.DataFrame:
    """Build lag/rolling features where every feature precedes its target day."""
    s = prepare_price_series(series)
    frame = pd.DataFrame({"target": s})
    for lag in LAGS:
        frame[f"lag_{lag}"] = s.shift(lag)
    frame["roll_mean_7"] = s.shift(1).rolling(ROLLING_WINDOW, min_periods=ROLLING_WINDOW).mean()
    frame["day_of_week"] = s.index.dayofweek
    return frame.dropna()

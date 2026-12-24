"""Chronological holdout metrics for price-forecasting models."""
from __future__ import annotations
import numpy as np

def calculate_metrics(actual, predicted) -> dict:
    y = np.asarray(actual, dtype=float).reshape(-1)
    p = np.asarray(predicted, dtype=float).reshape(-1)
    if len(y) == 0 or len(y) != len(p):
        raise ValueError("actual and predicted must have the same non-zero length")
    if not np.isfinite(y).all() or not np.isfinite(p).all():
        raise ValueError("actual and predicted values must be finite")
    error = y - p
    positive = y > 0
    mape = float(np.mean(np.abs(error[positive]) / y[positive]) * 100) if positive.any() else None
    return {
        "mae": round(float(np.mean(np.abs(error))), 2),
        "rmse": round(float(np.sqrt(np.mean(error ** 2))), 2),
        "mape_percent": round(mape, 2) if mape is not None else None,
        "sample_count": int(len(y)),
    }

def chronological_split(frame, test_fraction: float = 0.2):
    """Split already date-ordered rows; final fraction is reserved for testing."""
    if not 0 < test_fraction < 1:
        raise ValueError("test_fraction must be between 0 and 1")
    if len(frame) < 2:
        raise ValueError("At least two rows are required")
    cutoff = int(len(frame) * (1 - test_fraction))
    cutoff = min(max(cutoff, 1), len(frame) - 1)
    return frame.iloc[:cutoff].copy(), frame.iloc[cutoff:].copy()

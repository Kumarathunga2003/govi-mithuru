import numpy as np
import pandas as pd
import pytest

from app import forecasting


def make_series(days: int = 200, seed: int = 0) -> pd.Series:
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2025-01-01", periods=days, freq="D")
    values = 200 + 20 * np.sin(np.arange(days) / 15) + rng.normal(0, 3, days)
    return pd.Series(values, index=idx)


def test_features_use_only_past_values():
    """No leakage: changing a future price must not change earlier feature rows."""
    s = make_series(120)
    before = forecasting.build_supervised(s)
    changed = s.copy()
    changed.iloc[-1] += 1000  # alter the most recent day only
    after = forecasting.build_supervised(changed)
    common = before.index.intersection(after.index).drop(changed.index[-1], errors="ignore")
    pd.testing.assert_frame_equal(
        before.loc[common, forecasting.FEATURES], after.loc[common, forecasting.FEATURES]
    )


def test_feature_row_matches_training_features():
    s = make_series(120)
    frame = forecasting.build_supervised(s)
    day = frame.index[-1]
    history = list(s[:day - pd.Timedelta(days=1)].values)
    row = forecasting.feature_row(history, day).iloc[0]
    assert row["lag_1"] == pytest.approx(frame.loc[day, "lag_1"])
    assert row["roll_mean_7"] == pytest.approx(frame.loc[day, "roll_mean_7"])


@pytest.mark.parametrize("model", forecasting.MODEL_NAMES)
def test_forecast_returns_seven_consecutive_days(model):
    s = make_series(120)
    out = forecasting.forecast(s, model, days=7)
    assert len(out) == 7
    dates = pd.to_datetime(out["date"])
    assert list(dates) == [s.index[-1] + pd.Timedelta(days=h) for h in range(1, 8)]
    assert (out["predicted_price_lkr_per_kg"] >= 0).all()


def test_naive_forecast_repeats_last_price():
    s = make_series(120)
    out = forecasting.forecast(s, "naive", days=3)
    assert set(out["predicted_price_lkr_per_kg"]) == {round(float(s.iloc[-1]), 2)}


def test_evaluation_reports_all_models_and_metrics():
    result = forecasting.evaluate_models(make_series(200))
    assert set(result["results"]) == {"naive", "random_forest", "gradient_boosting"}
    for metrics in result["results"].values():
        assert metrics["mae"] >= 0
        assert metrics["rmse"] >= metrics["mae"]
        assert metrics["test_days"] > 0


def test_chronological_split_is_last_twenty_percent():
    s = forecasting.clean_series(make_series(200))
    cutoff = forecasting.split_date(s)
    assert cutoff == s.index[160]


def test_short_series_is_rejected():
    with pytest.raises(ValueError):
        forecasting.clean_series(make_series(30))


def test_invalid_horizon_is_rejected():
    with pytest.raises(ValueError):
        forecasting.forecast(make_series(120), "random_forest", days=8)

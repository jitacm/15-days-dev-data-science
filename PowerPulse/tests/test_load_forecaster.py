import pandas as pd
import pytest
from src.load_forecaster import fit_and_forecast, evaluate_baseline


def _sample_daily_df():
    dates = pd.date_range("2026-01-01", periods=21, freq="D")
    values = [20.0 + (i % 7) * 1.5 for i in range(21)]
    return pd.DataFrame({
        "date": dates,
        "total_kwh": values,
        "readings": [1440] * 21,
    })


def test_fit_and_forecast_horizon():
    df = _sample_daily_df()
    forecast = fit_and_forecast(df, horizon_days=7, trend_window=7)

    assert len(forecast) == 7
    assert list(forecast.columns) == ["date", "day_name", "predicted_kwh"]
    assert (forecast["predicted_kwh"] > 0).all()


def test_evaluate_baseline_metrics():
    df = _sample_daily_df()
    result = evaluate_baseline(df, test_days=7, trend_window=7)

    assert result["train_days"] == 14
    assert result["test_days"] == 7
    assert result["mae"] >= 0
    assert result["rmse"] >= result["mae"]


def test_empty_dataframe():
    empty = pd.DataFrame(columns=["date", "total_kwh", "readings"])
    forecast = fit_and_forecast(empty, horizon_days=7)

    assert forecast.empty


def test_invalid_inputs():
    df = _sample_daily_df()
    with pytest.raises(ValueError, match="horizon_days"):
        fit_and_forecast(df, horizon_days=0)
    with pytest.raises(ValueError, match="Need more than"):
        evaluate_baseline(df, test_days=25)

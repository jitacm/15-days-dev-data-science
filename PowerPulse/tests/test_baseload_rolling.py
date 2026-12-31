import pandas as pd
from src.baseload_rolling import estimate_baseload, daily_rolling_energy


def test_estimate_baseload():
    sample = pd.DataFrame({
        "timestamp": pd.to_datetime([
            "2006-12-16 17:24:00",
            "2006-12-16 17:25:00",
            "2006-12-16 17:26:00",
            "2006-12-16 17:27:00",
        ]),
        "Global_active_power": [0.6, 1.2, 1.8, 2.4],
    })
    sample["kwh"] = sample["Global_active_power"] / 60.0

    stats = estimate_baseload(sample, percentile=0.25)

    assert round(stats["baseload_kw"], 3) == 1.05
    assert round(stats["total_kwh"], 4) == 0.10
    assert stats["baseload_kwh"] <= stats["total_kwh"]
    assert round(stats["baseload_kwh"] + stats["variable_kwh"], 4) == round(stats["total_kwh"], 4)


def test_daily_rolling_energy():
    sample = pd.DataFrame({
        "timestamp": pd.to_datetime([
            "2006-12-16 10:00:00",
            "2006-12-17 10:00:00",
            "2006-12-18 10:00:00",
        ]),
        "date": pd.to_datetime(["2006-12-16", "2006-12-17", "2006-12-18"]).date,
        "kwh": [10.0, 20.0, 30.0],
    })

    daily = daily_rolling_energy(sample, window=2)

    assert len(daily) == 3
    assert daily.loc[0, "rolling_7d_kwh"] == 10.0
    assert daily.loc[1, "rolling_7d_kwh"] == 15.0
    assert daily.loc[2, "rolling_7d_kwh"] == 25.0

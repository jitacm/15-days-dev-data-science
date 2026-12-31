import pandas as pd
from src.voltage_audit import (
    analyze_voltage_and_current,
    daily_voltage_summary,
    compute_vi_power_correlation,
)


def test_voltage_flags_and_daily_summary():
    sample = pd.DataFrame({
        "timestamp": pd.to_datetime([
            "2006-12-16 17:24:00",
            "2006-12-16 17:25:00",
            "2006-12-16 17:26:00",
        ]),
        "Voltage": [228.0, 238.0, 247.0],
        "Global_intensity": [10.0, 12.0, 15.0],
        "Global_active_power": [2.2, 2.8, 3.6],
    })

    out = analyze_voltage_and_current(sample)
    daily = daily_voltage_summary(out)

    assert daily.loc[0, "valid_minutes"] == 3
    assert daily.loc[0, "low_voltage_mins"] == 1
    assert daily.loc[0, "high_voltage_mins"] == 1
    assert round(daily.loc[0, "voltage_spread"], 2) == 19.0
    assert bool(daily.loc[0, "is_unstable_day"]) is True


def test_vi_power_correlation():
    sample = pd.DataFrame({
        "timestamp": pd.to_datetime([
            "2006-12-16 17:24:00",
            "2006-12-16 17:25:00",
            "2006-12-16 17:26:00",
        ]),
        "Voltage": [230.0, 230.0, 230.0],
        "Global_intensity": [5.0, 10.0, 15.0],
        "Global_active_power": [1.15, 2.30, 3.45],
    })

    out = analyze_voltage_and_current(sample)
    corr = compute_vi_power_correlation(out)

    assert round(corr, 4) == 1.0

import pandas as pd
from src.unmetered_energy import calculate_unmetered_energy, daily_unmetered_summary


def test_unmetered_energy_conversion():
    sample = pd.DataFrame({
        "timestamp": pd.to_datetime(["2006-12-16 17:24:00", "2006-12-16 17:25:00"]),
        "Global_active_power": [3.0, 3.0],  # 3 kW * (2/60 h) = 0.1 kWh
        "Sub_metering_1": [0.0, 0.0],
        "Sub_metering_2": [10.0, 10.0],     # 20 Wh = 0.02 kWh
        "Sub_metering_3": [15.0, 15.0],     # 30 Wh = 0.03 kWh
    })

    out = calculate_unmetered_energy(sample)
    daily = daily_unmetered_summary(out)

    assert round(daily.loc[0, "total_kwh"], 4) == 0.1
    assert round(daily.loc[0, "sub_total_kwh"], 4) == 0.05
    assert round(daily.loc[0, "unmetered_kwh"], 4) == 0.05
    assert round(daily.loc[0, "unmetered_pct"], 2) == 50.0
    assert bool(daily.loc[0, "is_partial_day"]) is True


def test_missing_values_excluded():
    sample = pd.DataFrame({
        "timestamp": pd.to_datetime(["2006-12-16 17:24:00", "2006-12-16 17:25:00"]),
        "Global_active_power": [6.0, None],
        "Sub_metering_1": [0.0, 0.0],
        "Sub_metering_2": [0.0, 0.0],
        "Sub_metering_3": [20.0, 20.0],
    })

    out = calculate_unmetered_energy(sample)
    daily = daily_unmetered_summary(out)

    assert daily.loc[0, "valid_minutes"] == 1
    assert round(daily.loc[0, "total_kwh"], 4) == 0.1
    assert round(daily.loc[0, "sub_total_kwh"], 4) == 0.02
    assert round(daily.loc[0, "unmetered_kwh"], 4) == 0.08

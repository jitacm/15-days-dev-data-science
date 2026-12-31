
import pandas as pd

from src.anomaly_detection import detect_hourly_anomalies


def make_data(hourly_values):
    timestamps = []
    powers = []

    for hour, energy in enumerate(hourly_values):
        timestamps.append(pd.Timestamp("2007-01-01") + pd.Timedelta(hours=hour))
        powers.append(energy * 60)

    return pd.DataFrame(
        {
            "Global_active_power": powers,
        },
        index=pd.DatetimeIndex(timestamps, name="date"),
    )


def test_detects_high_consumption():
    data = make_data([1, 1, 1, 1, 1, 10])

    result = detect_hourly_anomalies(data)

    assert result["Is anomaly"].iloc[-1]


def test_no_anomaly_in_constant_data():
    data = make_data([2, 2, 2, 2, 2])

    result = detect_hourly_anomalies(data)

    assert not result["Is anomaly"].any()


def test_empty_data():
    data = pd.DataFrame(
        {"Global_active_power": []},
        index=pd.DatetimeIndex([], name="date"),
    )

    result = detect_hourly_anomalies(data)

    assert result.empty
    assert "Is anomaly" in result.columns

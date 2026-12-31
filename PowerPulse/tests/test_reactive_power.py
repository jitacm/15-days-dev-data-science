import pandas as pd
import pytest

from src import reactive_power as rp


@pytest.fixture
def sample_data():
    index = pd.date_range("2007-02-01", periods=4, freq="h")
    return pd.DataFrame(
        {
            "Global_active_power": [2.0, 2.0, 2.0, 20.0],
            "Global_reactive_power": [1.0, 1.0, 1.0, 10.0],
        },
        index=index,
    )


def test_hourly_reactive_totals(sample_data):
    result = rp.reactive_totals(sample_data, "h")
    assert result.iloc[0]["Reactive Energy (kVARh)"] == pytest.approx(1 / 60)
    assert result.iloc[0]["Minutes observed"] == 1
    assert result.iloc[0]["Coverage (%)"] == pytest.approx(100 / 60)


def test_daily_reactive_totals(sample_data):
    result = rp.reactive_totals(sample_data, "D")
    assert result.iloc[0]["Reactive Energy (kVARh)"] == pytest.approx(13 / 60)


def test_active_reactive_comparison(sample_data):
    result = rp.active_reactive_comparison(sample_data, "h")
    assert result.iloc[0]["Active Energy (kWh)"] == pytest.approx(2 / 60)
    assert result.iloc[0]["Reactive-to-active ratio"] == pytest.approx(0.5)


def test_detect_high_reactive_period(sample_data):
    result = rp.detect_high_reactive_periods(sample_data, "h")
    assert result["Is high reactive"].sum() == 1
    assert result.iloc[-1]["Is high reactive"]


def test_empty_reactive_data():
    empty = pd.DataFrame(
        columns=["Global_active_power", "Global_reactive_power"],
        index=pd.DatetimeIndex([]),
    )
    result = rp.detect_high_reactive_periods(empty, "h")
    assert result.empty


def test_missing_reactive_column():
    data = pd.DataFrame(
        {"Global_active_power": [2.0]},
        index=pd.date_range("2007-02-01", periods=1, freq="h"),
    )
    with pytest.raises(ValueError, match="Global_reactive_power"):
        rp.reactive_totals(data, "h")

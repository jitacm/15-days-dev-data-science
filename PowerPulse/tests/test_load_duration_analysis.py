"""Regression tests for the PowerPulse load duration analysis."""

import pandas as pd
import pytest

from src.load_duration_analysis import (
    demand_summary,
    duration_at_or_above,
    load_duration_curve,
)


def make_data(values):
    index = pd.date_range("2007-01-01", periods=len(values), freq="min", name="date")
    return pd.DataFrame({"Global_active_power": values}, index=index)


def test_curve_sorts_in_descending_order():
    result = load_duration_curve(make_data([1.5, 3.0, 0.5, 2.0]))
    assert result["Demand (kW)"].tolist() == [3.0, 2.0, 1.5, 0.5]
    assert result.index.tolist() == [1, 2, 3, 4]


def test_curve_retains_source_timestamps():
    data = make_data([1.0, 3.0])
    result = load_duration_curve(data)
    assert result.loc[1, "Timestamp"] == data.index[1]
    assert result.loc[2, "Timestamp"] == data.index[0]


def test_peak_average_and_minimum_demand():
    result = demand_summary(make_data([1.0, 3.0, 2.0]))
    assert result["Peak demand (kW)"] == 3.0
    assert result["Average demand (kW)"] == 2.0
    assert result["Minimum demand (kW)"] == 1.0


def test_threshold_duration_percentages():
    result = duration_at_or_above(make_data([1.0, 2.0, 3.0, 4.0]), [2, 3, 5])
    assert result["Minutes at/above"].tolist() == [3, 2, 0]
    assert result["Time at/above (%)"].tolist() == [75.0, 50.0, 0.0]


def test_missing_and_non_numeric_values_are_excluded():
    data = make_data([1.0, None, "bad", 3.0])
    result = load_duration_curve(data)
    assert result["Demand (kW)"].tolist() == [3.0, 1.0]
    durations = duration_at_or_above(data, [1])
    assert durations.loc[0, "Observed minutes"] == 2


def test_empty_input_returns_empty_curve_and_nan_summary():
    data = make_data([])
    assert load_duration_curve(data).empty
    assert all(pd.isna(value) for value in demand_summary(data).values())
    assert pd.isna(duration_at_or_above(data, [1]).loc[0, "Time at/above (%)"])


def test_constant_values_are_supported():
    result = load_duration_curve(make_data([2.5, 2.5, 2.5]))
    assert result["Demand (kW)"].tolist() == [2.5, 2.5, 2.5]
    duration = duration_at_or_above(make_data([2.5, 2.5]), [2.5])
    assert duration.loc[0, "Time at/above (%)"] == 100.0


def test_duplicate_timestamps_are_counted_once():
    index = pd.DatetimeIndex(
        ["2007-01-01 00:00", "2007-01-01 00:00", "2007-01-01 00:01"],
        name="date",
    )
    data = pd.DataFrame({"Global_active_power": [1.0, 9.0, 2.0]}, index=index)
    result = load_duration_curve(data)
    assert result["Demand (kW)"].tolist() == [2.0, 1.0]


def test_missing_required_column_is_reported():
    data = pd.DataFrame(index=pd.DatetimeIndex([], name="date"))
    with pytest.raises(KeyError, match="Global_active_power"):
        load_duration_curve(data)

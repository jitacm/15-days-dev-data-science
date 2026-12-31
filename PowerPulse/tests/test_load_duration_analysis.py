"""Unit tests for PowerPulse load duration calculations."""

import numpy as np
import pandas as pd
import pytest

from src.load_duration_analysis import (
    DEFAULT_THRESHOLDS,
    demand_summary,
    load_duration_curve,
)


def test_curve_sorts_power_descending_and_calculates_duration():
    curve = load_duration_curve(pd.Series([2.0, 5.0, 1.0, 4.0]))
    assert curve["Active power (kW)"].tolist() == [5.0, 4.0, 2.0, 1.0]
    assert curve["Duration (%)"].tolist() == [25.0, 50.0, 75.0, 100.0]


def test_summary_calculates_peak_average_and_minimum():
    summary = demand_summary([2.0, 5.0, 1.0, 4.0])
    assert summary["Peak demand (kW)"] == 5.0
    assert summary["Average demand (kW)"] == 3.0
    assert summary["Minimum demand (kW)"] == 1.0
    assert summary["Valid readings"] == 4


def test_duration_percentage_uses_valid_observations():
    summary = demand_summary([1.0, 2.0, 3.0, 4.0], thresholds=(2, 3, 5))
    assert summary["Duration ≥ 2 kW (%)"] == 75.0
    assert summary["Duration ≥ 3 kW (%)"] == 50.0
    assert summary["Duration ≥ 5 kW (%)"] == 0.0


def test_missing_and_non_numeric_values_are_excluded():
    curve = load_duration_curve([3.0, None, "?", "bad", np.nan, 1.0])
    assert curve["Active power (kW)"].tolist() == [3.0, 1.0]
    summary = demand_summary([3.0, None, "?", "bad", np.nan, 1.0])
    assert summary["Valid readings"] == 2
    assert summary["Average demand (kW)"] == 2.0


def test_empty_input_returns_empty_curve_and_nan_statistics():
    curve = load_duration_curve([])
    summary = demand_summary([])
    assert curve.empty
    assert list(curve.columns) == ["Duration (%)", "Active power (kW)"]
    assert summary["Valid readings"] == 0
    assert np.isnan(summary["Peak demand (kW)"])
    assert np.isnan(summary["Average demand (kW)"])
    assert np.isnan(summary["Minimum demand (kW)"])
    assert np.isnan(summary[f"Duration ≥ {DEFAULT_THRESHOLDS[0]} kW (%)"])


def test_constant_values_produce_flat_curve():
    curve = load_duration_curve([2.5, 2.5, 2.5])
    assert curve["Active power (kW)"].tolist() == [2.5, 2.5, 2.5]
    assert curve["Duration (%)"].tolist() == pytest.approx(
        [100 / 3, 200 / 3, 100]
    )

"""Reactive power analysis for PowerPulse."""

import pandas as pd
from .time_series import unique_minutes
from .energy_analysis import energy


def reactive_totals(d, freq):
    """Aggregate minute-average reactive power into reactive energy."""
    if "Global_reactive_power" not in d.columns:
        raise ValueError("Global_reactive_power column is missing.")

    values = unique_minutes(d)["Global_reactive_power"]
    groups = energy(values).resample(freq)

    result = pd.DataFrame({
        "Reactive Energy (kVARh)": groups.sum(min_count=1),
        "Minutes observed": groups.count(),
    })
    result["Coverage (%)"] = (
        100 * result["Minutes observed"] / {"h": 60, "D": 1440}[freq]
    )
    return result


def active_reactive_comparison(d, freq):
    """Compare active and reactive energy over matching time intervals."""
    from .time_series import totals

    active = totals(d, freq)["Energy (kWh)"].rename("Active Energy (kWh)")
    reactive = reactive_totals(d, freq)["Reactive Energy (kVARh)"]

    result = pd.concat([active, reactive], axis=1)
    result["Reactive-to-active ratio"] = (
        result["Reactive Energy (kVARh)"]
        / result["Active Energy (kWh)"].where(
            result["Active Energy (kWh)"] != 0
        )
    )
    return result


def detect_high_reactive_periods(d, freq):
    """Flag unusually high reactive-energy intervals using the IQR rule."""
    result = active_reactive_comparison(d, freq)
    values = result["Reactive Energy (kVARh)"].dropna()

    result["Upper threshold (kVARh)"] = float("nan")
    result["Is high reactive"] = False

    if values.empty:
        return result

    q1 = values.quantile(0.25)
    q3 = values.quantile(0.75)
    upper_bound = q3 + 1.5 * (q3 - q1)

    result["Upper threshold (kVARh)"] = upper_bound
    result["Is high reactive"] = (
        result["Reactive Energy (kVARh)"] > upper_bound
    ).fillna(False)

    return result

"""Weekday vs. weekend hourly peak-load analysis for PowerPulse."""

from __future__ import annotations

import pandas as pd

from data_loader import load
from preprocessing import clean

SUB_METER_COLS = ["Sub_metering_1", "Sub_metering_2", "Sub_metering_3"]


def prepare_hourly_load(frame: pd.DataFrame) -> pd.DataFrame:
    """Clean raw power logs and return valid rows with hour and day_type."""
    if frame.empty:
        return pd.DataFrame(
            columns=["hour", "day_type", "Global_active_power", *SUB_METER_COLS]
        )

    cleaned = clean(frame)
    valid = cleaned.dropna(subset=["date", "Global_active_power"]).copy()
    if valid.empty:
        return pd.DataFrame(
            columns=["hour", "day_type", "Global_active_power", *SUB_METER_COLS]
        )

    valid["hour"] = valid["date"].dt.hour
    valid["day_type"] = valid["date"].dt.dayofweek.apply(
        lambda d: "Weekend" if d >= 5 else "Weekday"
    )
    cols = ["hour", "day_type", "Global_active_power", *SUB_METER_COLS]
    return valid[[c for c in cols if c in valid.columns]]


def hourly_load_summary(frame: pd.DataFrame) -> pd.DataFrame:
    """Summarize mean/median active power and sample count by day_type and hour."""
    prepared = prepare_hourly_load(frame)
    if prepared.empty:
        return pd.DataFrame(
            columns=[
                "day_type",
                "hour",
                "sample_count",
                "mean_active_power_kw",
                "median_active_power_kw",
            ]
        )

    summary = (
        prepared.groupby(["day_type", "hour"], as_index=False)
        .agg(
            sample_count=("Global_active_power", "size"),
            mean_active_power_kw=("Global_active_power", "mean"),
            median_active_power_kw=("Global_active_power", "median"),
        )
        .sort_values(["day_type", "hour"])
        .reset_index(drop=True)
    )
    summary["mean_active_power_kw"] = summary["mean_active_power_kw"].round(3)
    summary["median_active_power_kw"] = summary["median_active_power_kw"].round(3)
    return summary


def find_peak_load_hours(summary: pd.DataFrame) -> dict[str, dict[str, float | int]]:
    """Return the peak-load hour (highest mean kW) for each day_type."""
    peaks: dict[str, dict[str, float | int]] = {}
    if summary.empty:
        return peaks

    for day_type, group in summary.groupby("day_type"):
        top = group.sort_values(
            ["mean_active_power_kw", "hour"], ascending=[False, True]
        ).iloc[0]
        peaks[str(day_type)] = {
            "peak_hour": int(top["hour"]),
            "mean_active_power_kw": float(top["mean_active_power_kw"]),
            "median_active_power_kw": float(top["median_active_power_kw"]),
            "sample_count": int(top["sample_count"]),
        }
    return peaks


if __name__ == "__main__":
    raw = load()
    result = hourly_load_summary(raw)
    print(result.to_string(index=False))
    print("\nPeak load hours:", find_peak_load_hours(result))

"""Weekday vs. weekend peak-hour trip demand and duration analysis for UrbanFlow."""

from __future__ import annotations

import pandas as pd

from preprocessing import clean


def prepare_hourly_trips(frame: pd.DataFrame) -> pd.DataFrame:
    """Clean raw trips and return only valid trips with hour and day_type columns."""
    if frame.empty:
        return pd.DataFrame(columns=["hour", "day_type", "minutes"])

    cleaned = clean(frame)
    valid = cleaned[cleaned["status"] == "Valid"].copy()
    if valid.empty:
        return pd.DataFrame(columns=["hour", "day_type", "minutes"])

    valid["hour"] = valid["date"].dt.hour
    valid["day_type"] = valid["date"].dt.dayofweek.apply(
        lambda d: "Weekend" if d >= 5 else "Weekday"
    )
    return valid[["hour", "day_type", "minutes"]]


def hourly_summary(frame: pd.DataFrame) -> pd.DataFrame:
    """Summarize trip counts and median duration (minutes) by day_type and hour."""
    prepared = prepare_hourly_trips(frame)
    if prepared.empty:
        return pd.DataFrame(
            columns=["day_type", "hour", "trip_count", "median_minutes"]
        )

    summary = (
        prepared.groupby(["day_type", "hour"], as_index=False)
        .agg(
            trip_count=("minutes", "size"),
            median_minutes=("minutes", "median"),
        )
        .sort_values(["day_type", "hour"])
        .reset_index(drop=True)
    )
    summary["median_minutes"] = summary["median_minutes"].round(2)
    return summary


def find_peak_hours(summary: pd.DataFrame) -> dict[str, dict[str, float | int]]:
    """Return the peak hour, trip count, and median duration for each day_type."""
    peaks: dict[str, dict[str, float | int]] = {}
    if summary.empty:
        return peaks

    for day_type, group in summary.groupby("day_type"):
        top = group.sort_values(
            ["trip_count", "hour"], ascending=[False, True]
        ).iloc[0]
        peaks[str(day_type)] = {
            "peak_hour": int(top["hour"]),
            "trip_count": int(top["trip_count"]),
            "median_minutes": float(top["median_minutes"]),
        }
    return peaks


if __name__ == "__main__":
    raw = pd.read_csv("data/raw/citibike_trips.csv", dtype=str)
    result = hourly_summary(raw)
    print(result.to_string(index=False))
    print("\nPeak hours:", find_peak_hours(result))

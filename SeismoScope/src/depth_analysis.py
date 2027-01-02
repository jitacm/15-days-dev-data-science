"""Seismic depth-band and magnitude summary analysis for SeismoScope."""

from __future__ import annotations

import pandas as pd

from data_loader import load
from preprocessing import clean

MAJOR_MAG_THRESHOLD = 5.0


def classify_depth_band(depth_km: float) -> str:
    """Classify earthquake focal depth (km) into standard depth bands."""
    if depth_km < 70.0:
        return "Shallow (<70 km)"
    if depth_km < 300.0:
        return "Intermediate (70-300 km)"
    return "Deep (>=300 km)"


def prepare_depth_records(frame: pd.DataFrame) -> pd.DataFrame:
    """Clean raw earthquake records and assign depth bands to valid rows."""
    columns = ["depth", "mag", "depth_band", "type", "is_major"]
    if frame.empty:
        return pd.DataFrame(columns=columns)

    cleaned = clean(frame)
    valid = cleaned.dropna(subset=["depth", "mag"]).copy()
    valid = valid[valid["depth"] >= 0].copy()
    if valid.empty:
        return pd.DataFrame(columns=columns)

    valid["depth_band"] = valid["depth"].apply(classify_depth_band)
    valid["is_major"] = valid["mag"] >= MAJOR_MAG_THRESHOLD
    if "type" not in valid.columns:
        valid["type"] = "unknown"
    else:
        valid["type"] = valid["type"].fillna("unknown").astype(str).str.strip()
        valid.loc[valid["type"] == "", "type"] = "unknown"

    return valid[columns]


def depth_band_summary(frame: pd.DataFrame) -> pd.DataFrame:
    """Summarize event count, magnitude stats, and major-event share by depth band."""
    prepared = prepare_depth_records(frame)
    if prepared.empty:
        return pd.DataFrame(
            columns=[
                "depth_band",
                "event_count",
                "mean_mag",
                "max_mag",
                "mean_depth_km",
                "major_event_pct",
            ]
        )

    order = [
        "Shallow (<70 km)",
        "Intermediate (70-300 km)",
        "Deep (>=300 km)",
    ]
    summary = (
        prepared.groupby("depth_band", as_index=False)
        .agg(
            event_count=("mag", "size"),
            mean_mag=("mag", "mean"),
            max_mag=("mag", "max"),
            mean_depth_km=("depth", "mean"),
            major_event_pct=("is_major", lambda s: s.mean() * 100.0),
        )
    )
    summary["sort_key"] = summary["depth_band"].apply(
        lambda x: order.index(x) if x in order else len(order)
    )
    summary = (
        summary.sort_values("sort_key")
        .drop(columns=["sort_key"])
        .reset_index(drop=True)
    )
    summary["mean_mag"] = summary["mean_mag"].round(2)
    summary["max_mag"] = summary["max_mag"].round(2)
    summary["mean_depth_km"] = summary["mean_depth_km"].round(2)
    summary["major_event_pct"] = summary["major_event_pct"].round(2)
    return summary


def event_type_summary(frame: pd.DataFrame) -> pd.DataFrame:
    """Summarize event count and mean magnitude grouped by seismic event type."""
    prepared = prepare_depth_records(frame)
    if prepared.empty:
        return pd.DataFrame(columns=["type", "event_count", "mean_mag", "max_mag"])

    summary = (
        prepared.groupby("type", as_index=False)
        .agg(
            event_count=("mag", "size"),
            mean_mag=("mag", "mean"),
            max_mag=("mag", "max"),
        )
        .sort_values(["event_count", "mean_mag"], ascending=[False, False])
        .reset_index(drop=True)
    )
    summary["mean_mag"] = summary["mean_mag"].round(2)
    summary["max_mag"] = summary["max_mag"].round(2)
    return summary


if __name__ == "__main__":
    raw = load()
    print("=== Summary by Depth Band ===")
    print(depth_band_summary(raw).to_string(index=False))
    print("\n=== Summary by Event Type ===")
    print(event_type_summary(raw).to_string(index=False))

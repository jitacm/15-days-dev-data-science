"""Routing delay and timely-response analysis for ComplaintLens."""

from __future__ import annotations

import pandas as pd

from data_loader import load
from preprocessing import clean


def prepare_delay_records(frame: pd.DataFrame) -> pd.DataFrame:
    """Clean raw complaints and compute non-negative routing delay in days."""
    columns = [
        "Product",
        "Company",
        "Submitted via",
        "Timely response?",
        "delay_days",
        "is_timely",
    ]
    if frame.empty:
        return pd.DataFrame(columns=columns)

    cleaned = clean(frame)
    valid = cleaned.dropna(subset=["date", "sent"]).copy()
    if valid.empty:
        return pd.DataFrame(columns=columns)

    valid["delay_days"] = (valid["sent"] - valid["date"]).dt.days
    valid = valid[valid["delay_days"] >= 0].copy()
    if valid.empty:
        return pd.DataFrame(columns=columns)

    valid["is_timely"] = (
        valid["Timely response?"].astype("string").str.strip().str.lower() == "yes"
    )
    return valid[[c for c in columns if c in valid.columns]]


def delay_by_product(frame: pd.DataFrame) -> pd.DataFrame:
    """Summarize complaint count, delay days, and timely-response rate by Product."""
    prepared = prepare_delay_records(frame)
    if prepared.empty:
        return pd.DataFrame(
            columns=[
                "Product",
                "complaint_count",
                "mean_delay_days",
                "median_delay_days",
                "max_delay_days",
                "timely_rate_pct",
            ]
        )

    summary = (
        prepared.groupby("Product", dropna=False, as_index=False)
        .agg(
            complaint_count=("delay_days", "size"),
            mean_delay_days=("delay_days", "mean"),
            median_delay_days=("delay_days", "median"),
            max_delay_days=("delay_days", "max"),
            timely_rate_pct=("is_timely", lambda s: s.mean() * 100.0),
        )
        .sort_values(
            ["complaint_count", "mean_delay_days"], ascending=[False, False]
        )
        .reset_index(drop=True)
    )
    summary["mean_delay_days"] = summary["mean_delay_days"].round(2)
    summary["median_delay_days"] = summary["median_delay_days"].round(2)
    summary["timely_rate_pct"] = summary["timely_rate_pct"].round(2)
    return summary


def delay_by_channel(frame: pd.DataFrame) -> pd.DataFrame:
    """Summarize mean routing delay and timely-response rate by submission channel."""
    prepared = prepare_delay_records(frame)
    if prepared.empty:
        return pd.DataFrame(
            columns=[
                "Submitted via",
                "complaint_count",
                "mean_delay_days",
                "timely_rate_pct",
            ]
        )

    summary = (
        prepared.groupby("Submitted via", dropna=False, as_index=False)
        .agg(
            complaint_count=("delay_days", "size"),
            mean_delay_days=("delay_days", "mean"),
            timely_rate_pct=("is_timely", lambda s: s.mean() * 100.0),
        )
        .sort_values("complaint_count", ascending=False)
        .reset_index(drop=True)
    )
    summary["mean_delay_days"] = summary["mean_delay_days"].round(2)
    summary["timely_rate_pct"] = summary["timely_rate_pct"].round(2)
    return summary


if __name__ == "__main__":
    raw = load()
    print("=== Routing Delay by Product ===")
    print(delay_by_product(raw).to_string(index=False))
    print("\n=== Routing Delay by Channel ===")
    print(delay_by_channel(raw).to_string(index=False))

"""Typed views leave the original strings available for inspection."""

import pandas as pd
import numpy as np


def number(series):
    return (
        pd.to_numeric(series, errors="coerce")
        .astype(float)
        .replace([np.inf, -np.inf], np.nan)
    )


def clean(frame: pd.DataFrame) -> pd.DataFrame:
    """Normalize source null markers on a separate frame."""
    d = frame.copy().replace(["", "?", "None", "null"], pd.NA)
    d["date"] = pd.to_datetime(d.started_at, format="ISO8601", errors="coerce")
    end = pd.to_datetime(d.ended_at, format="ISO8601", errors="coerce")
    minutes = (end - d.date).dt.total_seconds() / 60
    d["status"] = np.select(
        [minutes.isna(), minutes.lt(0)], ["Invalid time", "Negative"], default="Valid"
    )
    d["minutes"] = minutes.where(minutes >= 0)
    for key in ["start_lat", "start_lng"]:
        d[key] = number(d[key])
    return d


def window(d, start, end):
    """Calendar bounds include the entire final date."""
    return d.loc[
        (d.date >= pd.Timestamp(start))
        & (d.date < pd.Timestamp(end) + pd.Timedelta(days=1))
    ].copy()

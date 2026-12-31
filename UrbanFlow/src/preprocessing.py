
"""Typed views leave original source strings available for inspection."""

import numpy as np
import pandas as pd


def number(series: pd.Series) -> pd.Series:
    """Convert values to numeric, treating invalid and infinite values as missing."""
    return (
        pd.to_numeric(series, errors="coerce")
        .astype(float)
        .replace([np.inf, -np.inf], np.nan)
    )


def validate_coordinates(
    d: pd.DataFrame,
    prefix: str,
) -> pd.DataFrame:
    """Normalize and validate latitude and longitude for a coordinate pair."""
    lat_col = f"{prefix}_lat"
    lng_col = f"{prefix}_lng"

    if lat_col not in d.columns or lng_col not in d.columns:
        return d

    d[lat_col] = number(d[lat_col])
    d[lng_col] = number(d[lng_col])

    d.loc[~d[lat_col].between(-90, 90), lat_col] = np.nan
    d.loc[~d[lng_col].between(-180, 180), lng_col] = np.nan

    return d


def clean(frame: pd.DataFrame) -> pd.DataFrame:
    """Normalize timestamps and available coordinate pairs without changing source."""
    d = frame.copy().replace(["", "?", "None", "null"], pd.NA)

    d["date"] = pd.to_datetime(
        d["started_at"], format="ISO8601", errors="coerce"
    )
    end = pd.to_datetime(
        d["ended_at"], format="ISO8601", errors="coerce"
    )

    minutes = (end - d["date"]).dt.total_seconds() / 60

    d["status"] = np.select(
        [minutes.isna(), minutes.lt(0)],
        ["Invalid time", "Negative"],
        default="Valid",
    )
    d["minutes"] = minutes.where(minutes >= 0)

    for prefix in ("start", "end"):
        d = validate_coordinates(d, prefix)

    return d


def window(
    d: pd.DataFrame,
    start: str | pd.Timestamp,
    end: str | pd.Timestamp,
) -> pd.DataFrame:
    """Filter calendar dates, including the entire final date."""
    return d.loc[
        (d["date"] >= pd.Timestamp(start))
        & (d["date"] < pd.Timestamp(end) + pd.Timedelta(days=1))
    ].copy()

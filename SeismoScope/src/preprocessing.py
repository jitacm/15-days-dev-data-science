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
    d["date"] = pd.to_datetime(
        d.time, errors="coerce", utc=True, format="ISO8601"
    ).dt.tz_localize(None)
    for key in ["mag", "depth", "latitude", "longitude"]:
        d[key] = number(d[key])
    return d


def window(d, start, end):
    """Calendar bounds include the entire final date."""
    return d.loc[
        (d.date >= pd.Timestamp(start))
        & (d.date < pd.Timestamp(end) + pd.Timedelta(days=1))
    ].copy()

def validate_coordinates(frame: pd.DataFrame) -> pd.DataFrame:
    """Classify coordinate validity without modifying the source frame."""
    result = frame.copy()

    issues = pd.DataFrame(index=frame.index)
    numeric = {}

    for column in ["latitude", "longitude"]:
        source = frame[column].astype("string").str.strip()
        missing = source.isna() | source.isin(["", "?", "None", "null"])

        values = pd.to_numeric(source, errors="coerce").astype(float)
        non_numeric = ~missing & values.isna()
        non_finite = values.notna() & ~np.isfinite(values)

        issues[f"{column}_missing"] = missing
        issues[f"{column}_non_numeric"] = non_numeric
        issues[f"{column}_non_finite"] = non_finite

        numeric[column] = values

    issues["latitude_out_of_range"] = (
        numeric["latitude"].notna()
        & np.isfinite(numeric["latitude"])
        & ~numeric["latitude"].between(-90, 90)
    )

    issues["longitude_out_of_range"] = (
        numeric["longitude"].notna()
        & np.isfinite(numeric["longitude"])
        & ~numeric["longitude"].between(-180, 180)
    )

    result["coordinate_valid"] = ~issues.any(axis=1)

    result["coordinate_issue"] = issues.apply(
        lambda row: ", ".join(row.index[row].tolist()),
        axis=1,
    )

    return result

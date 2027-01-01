"""Typed views leave the original strings available for inspection."""

import pandas as pd


def clean(frame: pd.DataFrame) -> pd.DataFrame:
    """Normalize source null markers on a separate frame."""
    d = frame.copy()

    markers = {"", "?", "none", "null"}

    for column in d.select_dtypes(include=["object", "string"]).columns:
        normalized = d[column].str.strip().str.casefold()
        d[column] = d[column].mask(normalized.isin(markers), pd.NA)

    d["date"] = pd.to_datetime(d["Date received"], errors="coerce", format="ISO8601")
    d["sent"] = pd.to_datetime(
        d["Date sent to company"], errors="coerce", format="ISO8601"
    )
    return d

def window(d, start, end):
    """Calendar bounds include the entire final date."""
    return d.loc[
        (d.date >= pd.Timestamp(start))
        & (d.date < pd.Timestamp(end) + pd.Timedelta(days=1))
    ].copy()

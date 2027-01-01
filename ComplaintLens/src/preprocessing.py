"""Typed views leave the original strings available for inspection."""

import pandas as pd


def clean(frame: pd.DataFrame) -> pd.DataFrame:
    """Normalize source null markers on a separate frame."""
    d = frame.copy().replace(["", "?", "None", "null"], pd.NA)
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

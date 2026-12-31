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
        d.Date + " " + d.Time, format="%d/%m/%Y %H:%M:%S", errors="coerce"
    )
    for key in frame.columns[2:]:
        d[key] = number(d[key])
    d["row_id"] = frame.index.astype(str)
    d = d.set_index("date", drop=False).sort_index()
    return d


def window(d, start, end):
    """Calendar bounds include the entire final date."""
    return d.loc[
        (d.date >= pd.Timestamp(start))
        & (d.date < pd.Timestamp(end) + pd.Timedelta(days=1))
    ].copy()

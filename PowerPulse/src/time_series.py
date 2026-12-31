"""Time series for PowerPulse."""

import pandas as pd

SUPPORTED_FREQUENCIES = {"h": 60, "D": 1440}


def unique_minutes(d):
    """Use the first row per recorded minute without imputing gaps."""
    return d.loc[d.index.notna() & ~d.index.duplicated()].sort_index()


def totals(d, freq):
    if freq not in SUPPORTED_FREQUENCIES:
        supported = ", ".join(repr(value) for value in sorted(SUPPORTED_FREQUENCIES))
        raise ValueError(f"Unsupported frequency {freq!r}. Supported frequencies: {supported}")

    from .energy_analysis import energy

    a = unique_minutes(d).Global_active_power
    groups = energy(a).resample(freq)
    result = pd.DataFrame(
        {"Energy (kWh)": groups.sum(min_count=1), "Minutes observed": groups.count()}
    )
    result["Coverage (%)"] = (
        100 * result["Minutes observed"] / SUPPORTED_FREQUENCIES[freq]
    )
    return result
